#
# Copyright 2026 Zilogic Systems
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
# http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
"""
Author: Zilogic Systems <code@zilogic.com>
"""
from zaero.bridge.connection_modules import ConnectionModules
from zaero.bridge.database_module import DatabaseModule
import zaero.utils.zi_logger as zi_logger

class PDUError(Exception):
    """Represents an error in the PDU Controller."""

class PduController(DatabaseModule, ConnectionModules):
    """A library providing keywords for the ZUS-PDU Controller."""

    ROBOT_AUTO_KEYWORDS = False
    ROBOT_LIBRARY_SCOPE = 'Global'

    def __init__(self):
            zi_logger.print_context()
            self.PDU_interface = None
            DatabaseModule.__init__(self)
            ConnectionModules.__init__(self)
            self.__db_obj = self.get_database_module_object()
            zi_logger.log(f"==== db_obj : {self.__db_obj}")
            zi_logger.log("zaero.utila.PDUController.__init__() : END")

    def pdu_on(self, device, port: int) -> bytes:
        """Turn ON the PDU specified by ``port``.

        ``port`` must be a value in the range 1 to 8.

        *Example*

        | PDU ON |  1 |
        | PDU ON |  5 |
        """
        zi_logger.print_context()
        connection = self.__db_obj.read_from_database(device, 'connection')
        connection_obj = self.get_connection_module_object(connection)
        command = f"S{port}\r"
        output, error = connection_obj.execute_command(device, command, return_stderr=True)
        if error != '':
            raise RuntimeError(f"Command execution failed: {command}. stderr: {error.strip()}")
        return output

    def pdu_off(self, device, port: int) -> bytes:
        """Turn OFF the PDU switch specified by ``port``.

        ``port`` must be a value in the range 1 to 8.

        *Example*

        | PDU OFF | 2 |
        | PDU OFF | 4 |
        """
        zi_logger.print_context()
        connection = self.__db_obj.read_from_database(device, 'connection')
        connection_obj = self.get_connection_module_object(connection)
        command = f"C{port}\r"
        output, error = connection_obj.execute_command(device, command, return_stderr=True)
        if error != '':
            raise RuntimeError(f"Command execution failed: {command}. stderr: {error.strip()}")
        return output

    def pdu_switch_all(self,device) -> bytes:
        """Turn ON all PDU ports.

        *Example*

        | PDU SWITCH ALL |
        """
        zi_logger.print_context()
        connection = self.__db_obj.read_from_database(device, 'connection')
        connection_obj = self.get_connection_module_object(connection)
        command = f"SA\r"
        output, error = connection_obj.execute_command(device, command, return_stderr=True)
        if error != '':
            raise RuntimeError(f"Command execution failed: {command}. stderr: {error.strip()}")
        return output.strip()

    def pdu_reset_all(self,device) -> bytes:
        """Turn OFF all PDU ports.

        *Example*
    
        | PDU RESET ALL |
        """
        zi_logger.print_context()
        connection = self.__db_obj.read_from_database(device, 'connection')
        connection_obj = self.get_connection_module_object(connection)
        command = f"CA\r"
        output, error = connection_obj.execute_command(device, command, return_stderr=True)
        if error != '':
            raise RuntimeError(f"Command execution failed: {command}. stderr: {error.strip()}")
        return output.strip()

    def get_pdu_hex_value(self, ports_on):
        """Convert the list of ON port numbers into a hexadecimal value."""
        binary_value = 0
        for port in ports_on:
            port = int(port)
            if not 1 <= port <= 8:
                raise ValueError(f"Invalid PDU port: {port}")
            binary_value |= (1 << (port - 1))
        binary_string = format(binary_value, '08b')
        hex_value = format(int(binary_string, 2), '02X')
        zi_logger.log(f"PDU Binary Value: {binary_string}, Hex Value: {hex_value}")
        return hex_value

    def pdu_write(self, device, enable_devices, turn_on):
        """Switch enabled devices ON/OFF while keeping controller ON.

        Args:
            device: PDU device name.
            enable_devices: List of enabled device names.
            turn_on: True to turn ON enabled devices,
                     False to turn OFF enabled devices.
        """
        zi_logger.print_context()
        if not isinstance(turn_on, bool):
            raise ValueError("turn_on must be True or False")
        connection = self.__db_obj.read_from_database(device, 'connection')
        connection_obj = self.get_connection_module_object(connection)
        ports_on = [self.__db_obj.read_from_database(device, 'controller')]
        # Add enabled device ports when turning them ON.
        if turn_on:
            for dev in enable_devices:
                port = self.__db_obj.read_from_database(device, dev)
                ports_on.append(port)
        # Convert port numbers into hexadecimal.
        hex_value = self.get_pdu_hex_value(ports_on)
        # Send Write command to PDU.
        command = f"W{hex_value}\r"
        zi_logger.log(f"PDU Write Command: {command.strip()}")
        zi_logger.log(f"PDU Ports ON: {ports_on}")
        output, error = connection_obj.execute_command(device, command, return_stderr=True)
        
        if error != '':
            raise RuntimeError(f"PDU write command failed: {command}. stderr: {error.strip()}")

        if isinstance(output, bytes):
            output = output.decode().strip()
        else:
            output = str(output).strip()
        return output

