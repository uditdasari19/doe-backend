from tools.dimensional_capabilities.tools.text_to_3d_point_cloud import text_to_3d_point_cloud
from tools.dimensional_capabilities.tools.image_to_3d_point_cloud import image_to_3d_point_cloud
from tools.dimensional_capabilities.tools.identify_objects_in_image import identify_objects_in_image  
from dynamic_tool_wrapper.dynamic_tool_wrapper import (
    DynamicToolWrapper,
)


TOOLS = [
    DynamicToolWrapper(tool=tool)  # Directly pass the tool instance
    for tool in [
        text_to_3d_point_cloud,
        image_to_3d_point_cloud,
        identify_objects_in_image,
    ]
]
