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

