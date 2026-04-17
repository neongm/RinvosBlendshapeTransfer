import bpy
from . import properties
from . import operators
from . import ui

def register():
    properties.register_properties()
    operators.register_operators()
    ui.register_ui()

def unregister():
    ui.unregister_ui()
    operators.unregister_operators()
    properties.unregister_properties()

if __name__ == "__main__":
    register()
