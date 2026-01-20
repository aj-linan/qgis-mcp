from qgis.core import QgsProject
from qgis.PyQt.QtCore import QTimer
from qgis.PyQt.QtWidgets import QAction, QMessageBox
import traceback
import io
import sys
from .network_server import NetworkServer, request_queue

class McpBridgePlugin:
    def __init__(self, iface):
        self.iface = iface
        self.server = None
        self.timer = None

    def initGui(self):
        # Start the network server
        self.server = NetworkServer(port=12345)
        self.server.start()

        # Start polling timer (check every 100ms)
        self.timer = QTimer()
        self.timer.timeout.connect(self.poll_queue)
        self.timer.start(100)
        
        # Add a toolbar icon or menu item (optional but good for visibility)
        self.action = QAction("MCP Bridge Status", self.iface.mainWindow())
        self.action.triggered.connect(self.show_status)
        self.iface.addPluginToMenu("&MCP Bridge", self.action)
        
        print("MCP Bridge Plugin Initialized")

    def unload(self):
        if self.server:
            self.server.stop()
        if self.timer:
            self.timer.stop()
        self.iface.removePluginMenu("&MCP Bridge", self.action)

    def show_status(self):
        port = self.server.port if self.server else "Unknown"
        running = self.server.is_alive() if self.server else False
        QMessageBox.information(
            self.iface.mainWindow(), 
            "MCP Bridge Status", 
            f"Server Running: {running}\nPort: {port}"
        )

    def poll_queue(self):
        # Process all pending requests
        while not request_queue.empty():
            command, data, done_event, result_container = request_queue.get()
            
            try:
                if command == 'get_layers':
                    layers = []
                    for layer in QgsProject.instance().mapLayers().values():
                        layers.append({
                            'id': layer.id(),
                            'name': layer.name(),
                            'type': layer.type().name, # Vector/Raster
                            'provider': layer.providerType()
                        })
                    result_container['result'] = {'layers': layers}
                    
                elif command == 'get_project_info':
                    proj = QgsProject.instance()
                    info = {
                        'title': proj.title(),
                        'crs': proj.crs().authid(),
                        'filename': proj.fileName()
                    }
                    result_container['result'] = info
                    
                elif command == 'get_fields':
                    layer_name = data.get('layer_name')
                    layers = QgsProject.instance().mapLayersByName(layer_name)
                    if not layers:
                        result_container['result'] = {'error': f"Layer '{layer_name}' not found"}
                    else:
                        layer = layers[0]
                        fields = []
                        for field in layer.fields():
                            fields.append({
                                'name': field.name(),
                                'type': field.typeName(),
                                'comment': field.comment()
                            })
                        result_container['result'] = {'fields': fields}

                elif command == 'get_features':
                    layer_name = data.get('layer_name')
                    limit = data.get('limit', 5)
                    layers = QgsProject.instance().mapLayersByName(layer_name)
                    if not layers:
                        result_container['result'] = {'error': f"Layer '{layer_name}' not found"}
                    else:
                        layer = layers[0]
                        features_data = []
                        count = 0
                        for feat in layer.getFeatures():
                            if count >= limit:
                                break
                            feat_dict = {}
                            # Only get attributes, geometry acts weird in JSON sometimes
                            for field in layer.fields():
                                val = feat[field.name()]
                                # Handle generic types that might not serialize well
                                feat_dict[field.name()] = str(val) if val is not None else None
                            features_data.append(feat_dict)
                            count += 1
                        result_container['result'] = {'features': features_data, 'count': count}
                    
                elif command == 'run_script':
                    code = data.get('code', '')
                    # Capture stdout
                    old_stdout = sys.stdout
                    redirected_output = io.StringIO()
                    sys.stdout = redirected_output
                    
                    local_scope = {
                        'iface': self.iface,
                        'QgsProject': QgsProject,
                        'project': QgsProject.instance()
                    }
                    
                    try:
                        exec(code, {}, local_scope)
                        output = redirected_output.getvalue()
                        result_container['result'] = {'output': output, 'status': 'success'}
                    except Exception as e:
                        result_container['result'] = {'error': str(e), 'traceback': traceback.format_exc()}
                    finally:
                        sys.stdout = old_stdout
                        
            except Exception as e:
                result_container['error'] = str(e)
            
            # Signal that we are done
            done_event.set()
