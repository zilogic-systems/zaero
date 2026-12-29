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
from zaero.bridge.utils_modules import UtilsModules
from zaero.bridge.platform_modules import PlatformModules
from robot.api.deco import keyword
import importlib
import inspect


class PduControl(DatabaseModule,UtilsModules, ConnectionModules,PlatformModules):

    ROBOT_AUTO_KEYWORDS = False
    ROBOT_LIBRARY_SCOPE = 'Global'

    def __init__(self):
        zi_logger.print_context()
        DatabaseModule.__init__(self)
        UtilsModules.__init__(self)
        ConnectionModules.__init__(self)
        PlatformModules.__init__(self)
        self.db_obj = self.get_database_module_object()
        self.pdu_objects = {}
        zi_logger.log("PDUControl __init__ : END")

    def _get_pdu_type(self, device):
        """Read PDU type from infra.yaml (e.g. pdu: type: 'zilogic')."""
        zi_logger.print_context()
        try:
            pdu_type = self.db_obj.read_from_database(device, "type")
        except RuntimeError as err:
            raise ValueError(f"PDU type is not configured for {device} in infra.yaml") from err
        if not pdu_type:
            raise ValueError(f"PDU type is empty for {device} in infra.yaml")
        return str(pdu_type).strip().lower()

    def _get_pdu_object(self, device):
        zi_logger.print_context()
        pdu_type = self._get_pdu_type(device)
        if pdu_type == "zaero":
            self.pdu_objects[pdu_type] = self.get_utils_module_object('pdu')
        else:
            self.pdu_objects[pdu_type] = self._load_plugin_pdu(pdu_type)
        return self.pdu_objects[pdu_type]

    def _load_plugin_pdu(self, pdu_type):
        zi_logger.print_context()
        if pdu_type in self.pdu_objects:
            zi_logger.log(f"PDU plugin object for '{pdu_type}' already loaded, reusing it")
            return self.pdu_objects[pdu_type]
        else:
            zi_logger.log(f"Loading PDU plugin for '{pdu_type}'")
            module_name = f"{pdu_type}.pdu"
            try:
                pdu_module = importlib.import_module(module_name)
            except ImportError as err:
                raise ImportError(f"PDU plugin module '{module_name}' could not be imported") from err
            for name, pdu_class in inspect.getmembers(pdu_module, inspect.isclass):
                # Select only classes defined in this PDU module
                if pdu_class.__module__ != pdu_module.__name__:
                    continue
                # Check whether the class implements the PDU interface
                if (callable(getattr(pdu_class, "pdu_on", None))
                    and callable(getattr(pdu_class, "pdu_off", None))):
                    zi_logger.log(f"PDU plugin class selected: {module_name}.{name}")
                    return pdu_class()
            raise ImportError(f"No PDU implementation with pdu_on() and pdu_off() found in '{module_name}'")

    @keyword("Pdu ON")
    def pdu_on(self, device, port: int) -> None:
        zi_logger.print_context()
        pdu_obj = self._get_pdu_object(device)
        pdu_obj.pdu_on(device,port)
        return pdu_obj

    @keyword("Pdu OFF")
    def pdu_off(self, device, port: int) -> None:
        zi_logger.print_context()
        pdu_obj = self._get_pdu_object(device)
        pdu_obj.pdu_off(device,port)
        return pdu_obj

    @keyword("Pdu Switch All")
    def pdu_switch_all(self,device) -> None:
        zi_logger.print_context()
        pdu_obj = self._get_pdu_object(device)
        pdu_obj.pdu_switch_all(device)
        return pdu_obj

    @keyword("Pdu Reset All")
    def pdu_reset_all(self,device) -> None:
        zi_logger.print_context()
        pdu_obj = self._get_pdu_object(device)
        pdu_obj.pdu_reset_all(device)
        return pdu_obj

    @keyword("Pdu Write")
    def pdu_write(self, device, enable_devices, turn_on):
        zi_logger.print_context()
        pdu_obj = self._get_pdu_object(device)
        pdu_obj.pdu_write(device, enable_devices, turn_on)
        return pdu_obj