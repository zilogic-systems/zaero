# Copyright 2025 Zilogic Systems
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
import importlib
import inspect

from robot.api.deco import keyword

from zaero.bridge.database_module import DatabaseModule
from zaero.bridge.utils_modules import UtilsModules
import zaero.utils.zi_logger as zi_logger


class PacketSniffer(DatabaseModule,
                    UtilsModules):
    """
    PacketSniffer is a Robot Framework test library designed for  wireless sniffing automation.
    Provides monitor mode control, remote sniffing, and .pcap file fetching.

    The sniffer implementation is selected by ``type`` in infra.yaml:
    - ``zaero``      : built-in zaero sniffer
    - any other type : plugin class loaded from ``<type>/sniffer.py``
    """

    ROBOT_AUTO_KEYWORDS = False
    ROBOT_LIBRARY_SCOPE = 'Global'

    def __init__(self):
        zi_logger.print_context()
        DatabaseModule.__init__(self)
        UtilsModules.__init__(self)
        self.db_obj = self.get_database_module_object()
        self.sniffer_objects = {}
        zi_logger.log(f"==== db_obj : {self.db_obj}")
        zi_logger.log("PacketSniffer __init__ : END")

    def _get_sniffer_type(self, device):
        """Read sniffer type from infra.yaml (e.g. sniffer: type: 'zaero')."""
        zi_logger.print_context()
        try:
            sniffer_type = self.db_obj.read_from_database(device, "type")
        except RuntimeError as err:
            raise ValueError(f"Sniffer type is not configured for {device} in infra.yaml") from err
        if not sniffer_type:
            raise ValueError(f"Sniffer type is empty for {device} in infra.yaml")
        return str(sniffer_type).strip().lower()

    def _get_sniffer_object(self, device):
        zi_logger.print_context()
        sniffer_type = self._get_sniffer_type(device)
        if sniffer_type == "zaero":
            self.sniffer_objects[sniffer_type] = self.get_utils_module_object('sniffer')
        else:
            self.sniffer_objects[sniffer_type] = self._load_plugin_sniffer(sniffer_type)
        return self.sniffer_objects[sniffer_type]

    def _load_plugin_sniffer(self, sniffer_type):
        zi_logger.print_context()
        if sniffer_type in self.sniffer_objects:
            zi_logger.log(f"Sniffer plugin object for '{sniffer_type}' already loaded, reusing it")
            return self.sniffer_objects[sniffer_type]
        else:
            zi_logger.log(f"Loading sniffer plugin for '{sniffer_type}'")
            module_name = f"{sniffer_type}.sniffer"
            try:
                sniffer_module = importlib.import_module(module_name)
            except ImportError as err:
                raise ImportError(f"Sniffer plugin module '{module_name}' could not be imported") from err
            for name, sniffer_class in inspect.getmembers(sniffer_module, inspect.isclass):
                # Select only classes defined in this sniffer module
                if sniffer_class.__module__ != sniffer_module.__name__:
                    continue
                # Check whether the class implements the sniffer interface
                if (callable(getattr(sniffer_class, "start_frame_sniffing", None))
                    and callable(getattr(sniffer_class, "stop_frame_sniffing", None))):
                    zi_logger.log(f"Sniffer plugin class selected: {module_name}.{name}")
                    return sniffer_class()
            raise ImportError(f"No sniffer implementation with start_frame_sniffing() and "
                              f"stop_frame_sniffing() found in '{module_name}'")

    def _get_sniffer_method(self, sniffer_obj, name):
        """
        The zaero sniffer keeps some methods private (PacketSniffer.__<name>).
        Plugins provide the same methods with the plain public name.
        """
        private_name = f"_PacketSniffer__{name}"
        if hasattr(sniffer_obj, private_name):
            return getattr(sniffer_obj, private_name)
        return getattr(sniffer_obj, name)

    @keyword("Get Interface")
    def get_sniffer_interface(self,
                      device: str) -> str:
        zi_logger.print_context()
        sniffer_obj = self._get_sniffer_object(device)
        return self._get_sniffer_method(sniffer_obj, "get_interface")(device)

    @keyword("Check Monitor Mode")
    def check_monitor_mode(self,
                           device: str,
                           interface: str = None):
        zi_logger.print_context()
        sniffer_obj = self._get_sniffer_object(device)
        return self._get_sniffer_method(sniffer_obj, "check_monitor_mode")(device, interface)

    @keyword("Enable Monitor Mode")
    def enable_monitor_mode(self,
                            device: str):
        """
        Set the wireless interface to monitor mode.

        - ``device`` is the name given to the sniffer as mentioned
                     in the infra.yaml config file

        Example:
        | Enable Monitor Mode | sniffer |
        """
        zi_logger.print_context()
        sniffer_obj = self._get_sniffer_object(device)
        return sniffer_obj.enable_monitor_mode(device)

    @keyword("Disable Monitor Mode")
    def disable_monitor_mode(self,
                             device: str):
        zi_logger.print_context()
        sniffer_obj = self._get_sniffer_object(device)
        return sniffer_obj.disable_monitor_mode(device)

    @keyword("Lock Monitor Channel")
    def lock_monitor_channel(self,
                             device: str,
                             channel: int,
                             bandwidth: str) -> bool:
        zi_logger.print_context()
        sniffer_obj = self._get_sniffer_object(device)
        return sniffer_obj.lock_monitor_channel(device, channel, bandwidth)

    @keyword("Set Sniffer Log Location")
    def set_sniffer_log_location(self,
                                 device: str,
                                 path: str) -> bool:
        zi_logger.print_context()
        sniffer_obj = self._get_sniffer_object(device)
        return sniffer_obj.set_sniffer_log_location(device, path)

    @keyword("Set Sniffer Log File")
    def set_sniffer_log_file(self,
                             device: str,
                             filename: str) -> bool:
        zi_logger.print_context()
        sniffer_obj = self._get_sniffer_object(device)
        return sniffer_obj.set_sniffer_log_file(device, filename)

    @keyword("Start Frame Sniffing")
    def start_frame_sniffing(self,
                             device: str,
                             interface: str = None,
                             filter_expr: str = None,
                             timeout: int = None) -> bool:
        zi_logger.print_context()
        sniffer_obj = self._get_sniffer_object(device)
        return sniffer_obj.start_frame_sniffing(device, interface, filter_expr, timeout)

    @keyword("Stop Frame Sniffing")
    def stop_frame_Sniffing(self,
                            device: str) -> bool:
        zi_logger.print_context()
        sniffer_obj = self._get_sniffer_object(device)
        return sniffer_obj.stop_frame_sniffing(device)

    @keyword("Download Sniffed Pcap")
    def download_sniffed_pcap(self,
                              device: str,
                              remote_path: str = None,
                              local_path: str = None) -> str:
        zi_logger.print_context()
        sniffer_obj = self._get_sniffer_object(device)
        return sniffer_obj.download_sniffed_pcap(device, remote_path, local_path)

    @keyword("List Sniffed Pcap")
    def list_sniffed_pcap(self, device: str):
        zi_logger.print_context()
        sniffer_obj = self._get_sniffer_object(device)
        return sniffer_obj.list_sniffed_pcap(device)

    @keyword("Check Monitor Channel")
    def check_monitor_channel(self,
                              device: str,
                              interface: str = None) -> str:
        zi_logger.print_context()
        sniffer_obj = self._get_sniffer_object(device)
        return self._get_sniffer_method(sniffer_obj, "check_monitor_channel")(device, interface)

    @keyword("Check Monitor Bandwidth")
    def check_monitor_bandwidth(self,
                                device: str,
                                interface: str = None) -> str:
        zi_logger.print_context()
        sniffer_obj = self._get_sniffer_object(device)
        return self._get_sniffer_method(sniffer_obj, "check_monitor_bandwidth")(device, interface)

    @keyword("Delete Sniffed Pcap")
    def delete_sniffed_pcap(self, device: str, remote_path=None):
        zi_logger.print_context()
        sniffer_obj = self._get_sniffer_object(device)
        return sniffer_obj.delete_sniffed_pcap(device, remote_path)
