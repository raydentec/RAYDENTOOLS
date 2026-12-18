import bpy
import blf
from bpy.types import (
    Operator,
)
from bpy_extras.view3d_utils import location_3d_to_region_2d
from mathutils import Vector
from collections import namedtuple
from .rt_gizmo_ops import (
    SetDrawCenterAxes,
    SetForwardVector,
)
render_options = dict()
RenderOptions = namedtuple("RenderOptions", "show_overlays show_gizmos show_face_orientation show_edge_lengths use_raytracing show_forward show_center_axes")

def save_render_options(self, context):
    wm = context.window_manager
    self._options = RenderOptions(
        bpy.context.space_data.overlay.show_overlays, 
        bpy.context.space_data.show_gizmo, 
        bpy.context.space_data.overlay.show_face_orientation, 
        bpy.context.space_data.overlay.show_extra_edge_length, 
        bpy.context.scene.eevee.use_raytracing,
        bpy.context.window_manager.draw_forward_vector,
        bpy.context.window_manager.draw_center_axes,
    )
    render_options[wm.view_mode] = self._options
  

def set_render_options(self, context):
    wm = context.window_manager
    bpy.context.space_data.overlay.show_overlays = render_options[wm.view_mode].show_overlays
    bpy.context.space_data.show_gizmo = render_options[wm.view_mode].show_gizmos
    bpy.context.space_data.overlay.show_face_orientation = render_options[wm.view_mode].show_face_orientation
    bpy.context.space_data.overlay.show_extra_edge_length = render_options[wm.view_mode].show_edge_lengths
    bpy.context.scene.eevee.use_raytracing = render_options[wm.view_mode].use_raytracing
    SetForwardVector(render_options[wm.view_mode].show_forward, self, context)
    SetDrawCenterAxes(render_options[wm.view_mode].show_center_axes, self, context)
    
    
class view_toggle_view_modes(bpy.types.Operator):
    bl_idname = 'view3d.rt_view_toggle_view_modes'
    bl_label = 'Toggle View Mode'
    #bl_description = 'Calls Pie Operator 1'
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self, context):
        #try:
            wm = context.window_manager
            scene = bpy.context.scene
            save_render_options(self, context)
            
            if (wm.view_mode == 'MODELING'):
                wm.view_mode = 'RENDERING'
                if wm.view_mode not in render_options:
                    #create default options
                    new_options = RenderOptions(
                        False, 
                        False,
                        False, 
                        False,  
                        True,
                        False,
                        False,
                    )
                    render_options[wm.view_mode] = new_options
                
                bpy.context.space_data.shading.type = 'RENDERED'
                set_render_options(self, context)
                
                if "World_Render" in bpy.data.worlds:
                    world = bpy.data.worlds["World_Render"]
                    scene.world = world
                else:
                    self.report({'ERROR'}, "Create World_Render scene world first")
                    return {'CANCELLED'}
                    #new_world = bpy.data.worlds.new("New World")
                    #new_world.use_sky_paper = True
                    #scene.world = new_world
                    
            else:
                wm.view_mode = 'MODELING'
                
                if wm.view_mode not in render_options:
                    #create default options
                    new_options = RenderOptions(
                        True, 
                        True, 
                        True, 
                        True, 
                        False,
                        True,
                        True,
                    )
                    render_options[wm.view_mode] = new_options
                
                bpy.context.space_data.shading.type = 'MATERIAL'
                set_render_options(self, context)
                
                if "World" in bpy.data.worlds:
                    world = bpy.data.worlds["World"]
                    scene.world = world
                else:
                    self.report({'ERROR'}, "Create World_Render scene world first")
                    return {'CANCELLED'}
                
        
            return {'FINISHED'}
        #except:
        #    self.report({'ERROR'}, "Error occured: " + self.bl_idname)
        #    return {'CANCELLED'}


class view_toggle_edge_length(Operator):
    bl_idname = 'view3d.rt_view_toggle_edge_length'
    bl_label = 'Toggle Edge Length'
    #bl_description = 'Calls Pie Operator 1'
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self, context):
        try:
            bpy.context.space_data.overlay.show_extra_edge_length ^= 1
            return {'FINISHED'}
        except:
            self.report({'ERROR'}, "Error occured: " + self.bl_idname)
            return {'CANCELLED'}

class view_toggle_face_orientation(Operator):
    bl_idname = 'view3d.rt_view_toggle_face_orientation'
    bl_label = 'Toggle Face Orientation'
    #bl_description = 'Calls Pie Operator 1'
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self, context):
        try:
            bpy.context.space_data.overlay.show_face_orientation ^= 1
            return {'FINISHED'}
        except:
            self.report({'ERROR'}, "Error occured: " + self.bl_idname)
            return {'CANCELLED'}

class view_toggle_overlays(Operator):
    bl_idname = 'view3d.rt_view_toggle_overlays'
    bl_label = 'Toggle All Overlays'
    #bl_description = 'Calls Pie Operator 1'
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self, context):
        try:
            bpy.context.space_data.overlay.show_overlays ^= 1
            bpy.context.space_data.show_gizmo = bpy.context.space_data.overlay.show_overlays
            return {'FINISHED'}
        except:
            self.report({'ERROR'}, "Error occured: " + self.bl_idname)
            return {'CANCELLED'}

def hide_recursively(obj):
        for child in obj.children:
            #if (child.hide_viewport is False):
            hidden_objects.append(child)
            child.hide_set(True)
            hide_recursively(child)

hidden_objects = []

class HideHierarchy(Operator):
    bl_idname = 'view3d.rt_view_hide_hierarchy'
    bl_label = 'Hide Hierarchy'
    #bl_description = 'Calls Pie Operator 6'
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self, context):
        try:
            #active_obj = context.active_object
            selected_objs = context.selected_objects

            #if active_obj is None or (len(context.selected_objects) == 0):
            #    self.report({'ERROR'}, "No Object")
            #    return {'CANCELLED'}

            org_obj_list = {obj.name for obj in context.selected_objects}
            
            if (len(selected_objs) < 1):
                #Unhide all
                for o in hidden_objects:
                    o.hide_set(False)
                hidden_objects.clear()
            else:
                for obj in selected_objs:
                    hide_recursively(obj)
                    #for child in obj.children:
                        #child.hide_set(True)
                        #bpy.ops.object.select_hierarchy(direction='CHILD', extend=True)
        
            selected_objs = context.selected_objects
            for obj in selected_objs:
                hidden_objects.append(obj)
                obj.hide_set(True)
            
            for obj in selected_objs:
                if obj and obj.name in org_obj_list:
                    obj.select_set(False)
            
            bpy.context.view_layer.objects.active = None
        
            return {'FINISHED'}
        except:
            self.report({'ERROR'}, "Error occured: " + self.bl_idname)
            return {'CANCELLED'}

class ToggleBBox(bpy.types.Operator):
    bl_idname = "view3d.view_toggle_bbox"
    bl_label = 'Toggle Bounding Box'
    #bl_description = 'Calls Pie Operator 3'
    #bl_options = {'REGISTER', 'UNDO'}
    
    def modal(self, context, event):
        try:
            active_obj = context.active_object
            
            if active_obj is None:
                self._obj = None
            
            if self._obj is not active_obj:
                obj_new = active_obj
                bpy.context.view_layer.objects.active = self._obj
                if bpy.context.object is not None:
                    bpy.context.object.show_bounds = False
                bpy.context.view_layer.objects.active = obj_new
                self._obj = obj_new
                bpy.context.object.show_bounds = True
                #print(self._obj.dimensions)
            
            if not context.window_manager.my_operator_toggle:
                context.window_manager.event_timer_remove(self._timer)
                obj_new = active_obj
                if self._obj is not None:
                    bpy.context.view_layer.objects.active = self._obj
                    bpy.context.object.show_bounds = False
                bpy.context.view_layer.objects.active = obj_new
                return {'FINISHED'}
            
            return {'PASS_THROUGH'}
        except:
            self.report({'ERROR'}, "Error occured 1: " + self.bl_idname)
            return {'CANCELLED'}
        

    def invoke(self, context, event):
        try:
            self._timer = context.window_manager.event_timer_add(0.01, window=context.window)
            context.window_manager.modal_handler_add(self)
            active_obj = context.active_object
            if active_obj is not None:
                self._obj = active_obj
                bpy.context.object.show_bounds = True
            else:
                self._obj = None
            
            #print(self._obj.dimensions)
            return {'RUNNING_MODAL'}
        except:
            self.report({'ERROR'}, "Error occured 2: " + self.bl_idname)
            return {'CANCELLED'}

# --- Bounding box dimension labels -------------------------------------------

# Corner indices of Object.bound_box grouped by the axis each edge runs along.
# bound_box order: 0(-x-y-z) 1(-x-y+z) 2(-x+y+z) 3(-x+y-z) 4(+x-y-z) 5(+x-y+z) 6(+x+y+z) 7(+x+y-z)
BBOX_AXIS_EDGES = (
    ((0, 4), (1, 5), (2, 6), (3, 7)),  # X
    ((0, 3), (1, 2), (4, 7), (5, 6)),  # Y
    ((0, 1), (3, 2), (4, 5), (7, 6)),  # Z
)

_bbox_dims_handle = None


def format_length(scene, value):
    units = scene.unit_settings
    if units.system == 'NONE':
        return f"{value:.3f}"
    try:
        return bpy.utils.units.to_string(
            units.system, 'LENGTH', value * units.scale_length, precision=3)
    except Exception:
        return f"{value:.3f}"


def draw_bbox_dimensions_callback():
    context = bpy.context
    obj = context.active_object
    region = context.region
    rv3d = context.region_data
    if obj is None or region is None or rv3d is None:
        return
    if not context.window_manager.my_operator_toggle:
        return
    # Hide labels in any viewport whose overlays are turned off
    space = context.space_data
    if space is None or not space.overlay.show_overlays:
        return

    try:
        mw = obj.matrix_world
        corners = [mw @ Vector(c) for c in obj.bound_box]
        view_matrix = rv3d.view_matrix

        # Box center on screen, used to push labels outward off the edges
        center_2d = location_3d_to_region_2d(region, rv3d, sum(corners, Vector()) / 8.0)

        font_id = 0
        ui_scale = context.preferences.system.ui_scale
        blf.size(font_id, 14 * ui_scale)
        blf.color(font_id, *context.scene.rt_bbox_text_color)
        offset = 14 * ui_scale

        for axis, edges in enumerate(BBOX_AXIS_EDGES):
            # Collect screen position, outline distance and view depth per edge
            candidates = []
            for e in edges:
                mid = (corners[e[0]] + corners[e[1]]) * 0.5
                p2d = location_3d_to_region_2d(region, rv3d, mid)
                if p2d is None:
                    continue
                spread = (p2d - center_2d).length if center_2d is not None else 0.0
                depth = (view_matrix @ mid).z  # larger = closer to viewer
                candidates.append((spread, depth, p2d))
            if not candidates:
                continue

            # Prefer outline edges (far from box center on screen) so labels
            # don't sit inside the box; among those, take the nearest one.
            max_spread = max(c[0] for c in candidates)
            outline = [c for c in candidates if c[0] >= max_spread * 0.9]
            pos = max(outline, key=lambda c: c[1])[2]

            if center_2d is not None:
                outward = pos - center_2d
                if outward.length > 1e-4:
                    pos = pos + outward.normalized() * offset

            text = format_length(context.scene, obj.dimensions[axis])
            w, h = blf.dimensions(font_id, text)
            blf.position(font_id, pos.x - w * 0.5, pos.y - h * 0.5, 0)
            blf.draw(font_id, text)
    except Exception:
        pass


def tag_view3d_redraw(context):
    wm = context.window_manager
    for window in wm.windows:
        for area in window.screen.areas:
            if area.type == 'VIEW_3D':
                area.tag_redraw()


def bbox_dims_handle_add():
    global _bbox_dims_handle
    if _bbox_dims_handle is None:
        _bbox_dims_handle = bpy.types.SpaceView3D.draw_handler_add(
            draw_bbox_dimensions_callback, (), 'WINDOW', 'POST_PIXEL')


def bbox_dims_handle_remove():
    global _bbox_dims_handle
    if _bbox_dims_handle is not None:
        bpy.types.SpaceView3D.draw_handler_remove(_bbox_dims_handle, 'WINDOW')
        _bbox_dims_handle = None


def update_bbox_text_color(self, context):
    tag_view3d_redraw(context)


classes = (
    view_toggle_view_modes,
    view_toggle_edge_length,
    view_toggle_face_orientation,
    view_toggle_overlays,
    HideHierarchy,
    ToggleBBox,
)

def update_function(self, context):
    if self.my_operator_toggle:       
        bpy.ops.view3d.view_toggle_bbox('INVOKE_DEFAULT')
        bbox_dims_handle_add()
    else:
        bbox_dims_handle_remove()
    tag_view3d_redraw(context)
    return

def register():
    
    bpy.types.WindowManager.view_mode = bpy.props.EnumProperty(
        items = {
            ('MODELING', 'Modeling View', "-"),
            ('RENDERING', 'Rendering View', "-"),
        },
        name = "View Mode",
        #description = "Choose a method to separate mesh",
        default = 'MODELING'
    )
    
    bpy.types.WindowManager.my_operator_toggle = bpy.props.BoolProperty(default = False,update = update_function)

    bpy.types.Scene.rt_bbox_text_color = bpy.props.FloatVectorProperty(
        name = "Dimension Text Color",
        subtype = 'COLOR',
        size = 4,
        min = 0.0,
        max = 1.0,
        default = (0.0, 0.0, 0.0, 1.0),
        update = update_bbox_text_color,
    )
    

    for c in classes:
        bpy.utils.register_class(c)

def unregister():
    bbox_dims_handle_remove()
    del bpy.types.Scene.rt_bbox_text_color
    for c in classes:
       bpy.utils.unregister_class(c)