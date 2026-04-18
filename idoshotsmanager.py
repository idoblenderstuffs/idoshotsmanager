# shots manager by idoblenderstuffs
#
# i learned python and bpy in a day or so to create this addon
# and reimpliment basic functionality i loved in my previous software,
# source filmmaker.
#
# its been a few years since i used it, and animating has become an
# increasing pain in my arse ever since.
#
# im aware that other addons do this too, but the ones i could find were
# all paid for, around 20-30 dollars.
#
# putting creative software behind a paywall is immoral and goes against
# the beauty and purpose of art as a concept. i would never wish to charge
# for something that is made to help others like myself.
#
# i also felt like programming it myself to feel nice.
#
# hopefully i can expand this into more than just a shot manager, with more
# nice animation features from SFM that i can impliment. idoAnimsManager someday.
#
# i post to youtube @idoblenderstuffs occaisonally,
# its mostly community posts though updating you guys on stuff like
# my fangame ive been spending almost three years on.
# if you cant find me elsewhere its usually @idobutbad
#
# shoutout to @zerrekthedog for beta testing my addon.
# thanks to @kodopy for helping get rid of an annoying error that didn't seemingly
# effect anything but was being really intrusive.

# 0.0.1 - first version
# 0.0.2 - allows user to choose what collection contains shots
# 0.0.3 - automatically finds shots collection and works between scenes
# 0.0.4 - patched switching scenes from crashing everything most of the time
# 0.0.5 - now everything after a . will be ignored, meaning that shots with the same
#   range as others will work fine, or you can add extra context to a shot name
# 0.0.6 - shot clamping, clamped shot looping, current shot indictor which accounts
#   for multiple shots at once, tutorial placed in sub panel. added buttons to jump
#   left and right between shots. added option to place markers in the timeline to
#   dictate where currently loaded shots are.
# 0.0.7 - current shot text will now use . name instead of full name like the markers
#   and clamped shot looping audio was fixed.
# 0.0.8 - added option to stop searching shots for better fps while working on one looped shot
# 0.0.9 - moved panel to the context menu (the one you press N to see, in the viewport),
#   refactored a lot of code to split it apart,
#   new "edit shot" menu to reduce the amount of manual shot editing which lets you change label
#   name as well as start and end values easily,
#   improved syntax of the current shot list to have seperative commas,
#   added create shot button,
#   improved usability of shot clamping
#   improved usability of shot jumping
#   added advanced menu with optimisation settings

# future update notes to remember:
# add option for a more optimized method which saves all shots
#   to an array rather than checking each collection every frame
#   which needs to be refreshed with a button but it auto refreshes
#   too upon changing any elements of a shot using the ui provided.
# possible other optimization by replacing the camera changing code to
#   use the intended method with the timeline marker, at least while the
#   timeline markers are turned on.
# find a way to save values such as the timeline markers being turned on and such.

bl_info = {
    "name": "idoShotsManager",
    "author": "idoblenderstuffs",
    "description": "Reimplimentation of SFM's shots system.",
    "blender": (4, 5, 0),
    "version": (0, 0, 9),
    "location": "Properties",
    "category": "Scene",
}

import bpy
from bpy.props import StringProperty
from bpy.props import BoolProperty
from bpy.props import IntProperty
from bpy.props import CollectionProperty
from bpy.props import EnumProperty

shots_collection = "(move playhead to test)"
last_start = 0
last_end = 1000000000
shot_markers = []
current_shots_label = []

def find_shot_root():
    root = "(not found)"
    for collection in bpy.context.scene.collection.children:
        if collection.name[0:5].upper() == "SHOTS":
            root = collection.name
    return root

def get_shots(root, active=False, inactive=False):

    scene = bpy.context.scene
    frame = scene.frame_current

    shots = []
    starts = []
    ends = []
    labels = []
    actives = []
    index = []

    c_index = 0
    for c in bpy.data.collections.get(root).children:

        # get shot time and label
        d_shot = discect_shot(c.name)
        start = d_shot[0]
        end = d_shot[1]
        label = d_shot[2]

        # store that
        shots.append(c.name)
        starts.append(start)
        ends.append(end)
        labels.append(label)
        index.append(c_index)
        if frame >= starts[c_index] and frame <= ends[c_index]:
            actives.append(True)
        else:
            actives.append(False)

        c_index += 1

    if active == True or inactive == True:
        fshots = []
        fstarts = []
        fends = []
        flabels = []
        factives = []
        findex = []

        for s in range(len(shots)):
            if active == True:
                if frame >= starts[s] and frame <= ends[s]:
                    fshots.append(shots[s])
                    fstarts.append(starts[s])
                    fends.append(ends[s])
                    flabels.append(labels[s])
                    factives.append(actives[s])
                    findex.append(index[s])
            if inactive == True:
                if not frame >= starts[s] or not frame <= ends[s]:
                    fshots.append(shots[s])
                    fstarts.append(starts[s])
                    fends.append(ends[s])
                    flabels.append(labels[s])
                    factives.append(actives[s])
                    findex.append(index[s])
        return fshots, fstarts, fends, flabels, factives, findex
    else:
        return shots, starts, ends, labels, actives, index

def discect_shot(name):

    dash_index = 0
    dot_index = 0
    for l in range(len(name)):
        if name[l] == "-" and dash_index == 0:
            dash_index = l
        elif name[l] == "." and dot_index == 0:
            dot_index = l
    start = name[0 : dash_index]
    dot_comment = ""
    if dot_index == 0:
        end = name[dash_index+1: len(name)]
    else:
        end = name[dash_index+1 : dot_index]
        dot_comment = name[dot_index+1 : len(name)]

    label = ""
    label_cancel = False
    if dot_comment != "":
        label = dot_comment
    else:
        label = name
        label_cancel = True

    return int(start), int(end), label, label_cancel

def on_render_pre(scene):
    context = bpy.context
    wm = context.window_manager
    wm.is_rendering == True
def on_render_post(scene):
    context = bpy.context
    wm = context.window_manager
    wm.is_rendering == False
    scene = context.scene

    if wm.is_rendering_single:
        scene.frame_start = wm.old_project_start
        scene.frame_end = wm.old_project_end
        wm.is_rendering_single = False

def frame_update_pre(scene):
    context = bpy.context
    wm = context.window_manager

    if wm.update_timing == "PRE":
        frame_update(scene)
    if wm.update_timing == "HYBRID" and wm.is_rendering == True:
        frame_update(scene)

def frame_update_post(scene):
    context = bpy.context
    wm = context.window_manager

    if wm.update_timing == "POST":
        frame_update(scene)
    if wm.update_timing == "HYBRID" and wm.is_rendering == False:
        frame_update(scene)

#@bpy.app.handlers.persistent
def frame_update(scene):
    context = bpy.context
    wm = context.window_manager

    # clamp shot if thats set
    if wm.clamp_shot == True:
        if scene.frame_current < wm.last_start:
            bpy.context.scene.frame_set(wm.last_start)
        elif scene.frame_current > wm.last_end:
            if wm.loop_clamp_shot == True:
                bpy.ops.screen.animation_cancel()
                bpy.context.scene.frame_set(wm.last_start)
                bpy.ops.screen.animation_play()
            else:
                bpy.ops.screen.animation_cancel()
                bpy.context.scene.frame_set(wm.last_end)
                bpy.ops.screen.animation_play()

    if wm.enable_search == True:
        shots_collection = "Shots"
        shots_collection_found = False
        current_shots_labels_space = []
        current_shots_labels = []
        current_shots_shots = []
        current_shots_starts = []
        current_shots_ends = []
        current_shots_idxs = []

        shots_collection = find_shot_root()
        wm.shots_status = shots_collection

        if shots_collection != "(not found)":
            frame = scene.frame_current

            got_shots = get_shots(shots_collection)
            shots = got_shots[0]
            starts = got_shots[1]
            ends = got_shots[2]
            labels = got_shots[3]

            # apply shot
            for s in range(len(shots)):
                this_shot = bpy.data.collections.get(shots[s])

                if frame >= starts[s] and frame <= ends[s]:
                    current_shots_labels_space.append(labels[s] + ", ")
                    current_shots_labels.append(labels[s])
                    current_shots_shots.append(shots[s])
                    current_shots_starts.append(starts[s])
                    current_shots_ends.append(ends[s])
                    current_shots_idxs.append(s)

                    this_shot.hide_viewport = False
                    this_shot.hide_render = False

                    # set active camera
                    for cam in this_shot.all_objects:
                        if cam.type == "CAMERA":
                            scene.camera = cam

                else:
                    this_shot.hide_viewport = True
                    this_shot.hide_render = True

            wm.current_shot = "".join(current_shots_labels_space)

            wm.shot_amount = len(current_shots_shots)

            if wm.clamp_shot == True:
                wm.last_start = starts[wm.select_shot]
                wm.last_end = ends[wm.select_shot]

            if wm.disable_edit == False:
                wm.current_shot = labels[wm.select_shot]
                wm.shot_selected = shots[wm.select_shot]
                wm.edit_name = labels[wm.select_shot]
                wm.shot_selected_idx = wm.select_shot
                wm.edit_start = starts[wm.select_shot]
                wm.edit_end = ends[wm.select_shot]

def select_shot_update(self, context):
    wm = context.window_manager
    scene = bpy.context.scene
    scene.frame_set(scene.frame_current)

def edit_start_update(self, context):
    retime_shot(self, context)
def edit_end_update(self, context):
    retime_shot(self, context)

def retime_shot(self, context):
    wm = context.window_manager

    root = find_shot_root()
    the_shot = bpy.data.collections.get(root).children[wm.shot_selected_idx]

    d_shot = discect_shot(bpy.data.collections.get(root).children[wm.shot_selected_idx].name)
    label = d_shot[2]
    label_cancel = d_shot[3]

    if label_cancel:
        the_shot.name = str(wm.edit_start) + "-" + str(wm.edit_end)
    else:
        the_shot.name = str(wm.edit_start) + "-" + str(wm.edit_end) + "." + label


class SHOTS_OT_JumpLeft(bpy.types.Operator):
    bl_idname = "shots.jump_left"
    bl_label = "<- Jump Left"

    def execute(self, context):
        if context.window_manager.clamp_shot == True:
            context.window_manager.clamp_shot = False
            bpy.context.scene.frame_set(context.window_manager.last_start-1)
            context.window_manager.clamp_shot = True
        else:
            bpy.context.scene.frame_set(context.window_manager.last_start-1)

        return {"FINISHED"}

class SHOTS_OT_JumpRight(bpy.types.Operator):
    bl_idname = "shots.jump_right"
    bl_label = "Jump Right ->"

    def execute(self, context):
        if context.window_manager.clamp_shot == True:
            context.window_manager.clamp_shot = False
            bpy.context.scene.frame_set(context.window_manager.last_end+1)
            context.window_manager.clamp_shot = True
        else:
            bpy.context.scene.frame_set(context.window_manager.last_end+1)

        return {"FINISHED"}

class SHOTS_OT_CreateMarkers(bpy.types.Operator):
    bl_idname = "shots.create_markers"
    bl_label = "Create timeline markers"

    def execute(self, context):
        root = find_shot_root()
        got_shots = get_shots(root)
        starts = got_shots[1]
        ends = got_shots[2]
        labels = got_shots[3]

        scene = bpy.context.scene
        scene.timeline_markers.clear()
        for i in range(len(labels)):
            scene.timeline_markers.new(labels[i], frame = starts[i])
            scene.timeline_markers.new(labels[i]+"_end", frame = ends[i])
            # maybe add one to labels.len() if broken????
        return {"FINISHED"}

class SHOTS_OT_CreateShot(bpy.types.Operator):
    bl_idname = "shots.create_shot"
    bl_label = "Create new shot"

    def execute(self, context):
        root = find_shot_root()
        collection = bpy.data.collections.get(root)
        scene = context.scene
        new_shot = bpy.data.collections.new(str(scene.frame_start) + "-" + str(scene.frame_end))
        collection.children.link(new_shot)
        return {"FINISHED"}

class SHOTS_OT_DeleteShot(bpy.types.Operator):
    bl_idname = "shots.delete_shot"
    bl_label = "Delete shot"
    bl_options = {"UNDO"}

    def execute(self, context):
        wm = context.window_manager

        root = find_shot_root()
        the_shot = bpy.data.collections.get(root).children[wm.shot_selected_idx]

        bpy.data.collections.remove(the_shot)

        return {"FINISHED"}


class SHOTS_OT_ShotButton(bpy.types.Operator):
    bl_idname = "shots.shot_button"
    bl_label = "(something is broken)"
    bl_options = {"REGISTER"}

    shot_index: bpy.props.IntProperty(name="My Int")

    def execute(self, context):
        context.window_manager.select_shot = self.shot_index
        return {"FINISHED"}

class SHOTS_OT_ChangeName(bpy.types.Operator):
    bl_idname = "shots.change_name"
    bl_label = "Change name"

    def execute(self, context):
        wm = context.window_manager

        root = find_shot_root()
        the_shot = bpy.data.collections.get(root).children[wm.shot_selected_idx]

        if the_shot.name != wm.edit_name:

            dot_index = 0
            if "." in the_shot.name:
                for i in range(len(the_shot.name)):
                    if the_shot.name[i] == ".":
                        dot_index = i
                        break

            if wm.edit_name != "":
                if "." in the_shot.name:
                    the_shot.name = the_shot.name[ 0 : dot_index ] + "." + wm.edit_name
                else:
                    the_shot.name = the_shot.name + "." + wm.edit_name
            elif dot_index != 0:
                the_shot.name = the_shot.name[ 0 : dot_index ]

            # scene = bpy.context.scene
            # scene.frame_set(scene.frame_current)

        return {"FINISHED"}

class SHOTS_OT_SetStartHere(bpy.types.Operator):
    bl_idname = "shots.set_start_here"
    bl_label = "Set here"

    def execute(self, context):
        wm = context.window_manager
        scene = bpy.context.scene

        wm.edit_start = scene.frame_current
        if wm.edit_end <= wm.edit_start:
            wm.edit_end = wm.edit_start + 10
        retime_shot(self, context)

        scene.frame_set(scene.frame_current)

        return {"FINISHED"}

class SHOTS_OT_SetEndHere(bpy.types.Operator):
    bl_idname = "shots.set_end_here"
    bl_label = "Set here"

    def execute(self, context):
        wm = context.window_manager
        scene = bpy.context.scene

        wm.edit_end = scene.frame_current
        if wm.edit_start >= wm.edit_end:
            wm.edit_start = wm.edit_end - 10
        retime_shot(self, context)

        scene.frame_set(scene.frame_current)

        return {"FINISHED"}

class SHOTS_OT_RenderShot(bpy.types.Operator):
    bl_idname = "shots.render_shot"
    bl_label = "Render current shot (experimental)"
    bl_description = "Renders whichever shot is currently selected in the edit shot menu. I'm having trouble getting this to reflect your proper render settings so it'll use default for some reason."

    def execute(self, context):
        wm = context.window_manager
        scene = context.scene

        wm.old_project_start = scene.frame_start
        wm.old_project_end = scene.frame_end

        scene.frame_start = wm.edit_start
        scene.frame_end = wm.edit_end

        wm.is_rendering_single = True
        bpy.ops.render.render(animation=True)

# panels

class SHOTS_PT(bpy.types.Panel):
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Shots"

    def draw(self, context):
        pass

class SHOTS_PT_Manager(SHOTS_PT):
    bl_idname = "SHOTS_PT_Manager"
    bl_label = "Shots Manager"

    def draw(self, context):
        pass

class SHOTS_PT_Control(SHOTS_PT):
    bl_idname = "SHOTS_PT_Control"
    bl_label = "shouldn't exist"
    bl_parent_id = "SHOTS_PT_Manager"
    bl_options = {"HIDE_HEADER"}

    def draw(self, context):
        layout = self.layout

        layout.prop(context.window_manager, "shots_status")
        layout.prop(context.window_manager, "current_shot")

        layout.operator("shots.create_markers")
        layout.operator("shots.create_shot")

class SHOTS_PT_EditContainer(SHOTS_PT):
    bl_idname = "SHOTS_PT_EditContainer"
    bl_label = "Edit Shot"
    bl_parent_id = "SHOTS_PT_Manager"

    def draw(self, context):
        layout = self.layout

class SHOTS_PT_ShotList(SHOTS_PT):
    bl_idname = "SHOTS_PT_ShotList"
    bl_label = "Shot list"
    bl_parent_id = "SHOTS_PT_EditContainer"

    def draw(self, context):
        layout = self.layout
        wm = context.window_manager

        if wm.disable_edit == False:

            layout.prop(context.window_manager, "shot_list_filter")

            if wm.disable_edit == False and wm.enable_search == True:
                root = find_shot_root()
                got_shots = []
                if wm.shot_list_filter == "ACTIVE":
                    got_shots = get_shots(root, True)
                elif wm.shot_list_filter == "INACTIVE":
                    got_shots = get_shots(root, False, True)
                elif wm.shot_list_filter == "ALL":
                    got_shots = get_shots(root)

                for i in range(len(got_shots[0])):
                    icon = 0
                    if got_shots[4][i] == True:
                        icon = 8
                    else:
                        icon = 7
                    shotbutton = layout.operator("shots.shot_button", text=str(got_shots[0][i]), icon_value=icon)
                    shotbutton.shot_index = got_shots[5][i]

class SHOTS_PT_Edit(SHOTS_PT):
    bl_idname = "SHOTS_PT_Edit"
    bl_label = "Edit Shot"
    bl_parent_id = "SHOTS_PT_EditContainer"
    bl_options = {"HIDE_HEADER"}

    def draw(self, context):
        layout = self.layout
        wm = context.window_manager

        if wm.disable_edit == False:

            name_column = layout.column_flow(columns=2, align=True)
            name_column.prop(context.window_manager, "edit_name")
            name_column.operator("shots.change_name")

            start_box = layout.split(factor=0.8) # columns=2, align=True
            start_box.prop(context.window_manager, "edit_start")
            start_box.operator("shots.set_start_here")

            end_box = layout.split(factor=0.8)
            end_box.prop(context.window_manager, "edit_end")
            end_box.operator("shots.set_end_here")

            clamp_column = layout.column_flow(columns=2, align=False)
            clamp_column.prop(context.window_manager, "clamp_shot")
            clamp_column.prop(context.window_manager, "loop_clamp_shot")

            jump_column = layout.column_flow(columns=2, align=False)
            jump_column.operator("shots.jump_left")
            jump_column.operator("shots.jump_right")

            layout.operator("shots.delete_shot", icon_value=45)

class SHOTS_PT_Advanced(SHOTS_PT):
    bl_idname = "SHOTS_PT_Advanced"
    bl_label = "Advanced"
    bl_parent_id = "SHOTS_PT_Manager"

    def draw(self, context):
        layout = self.layout

        layout.label(text="Remember to read tooltips before doing anything!")
        layout.prop(context.window_manager, "enable_search")
        layout.prop(context.window_manager, "disable_edit")
        layout.prop(context.window_manager, "update_timing")

        layout.operator("shots.render_shot")

class SHOTS_PT_Credit(SHOTS_PT):
    bl_idname = "SHOTS_PT_Credit"
    bl_label = "(shouldnt exist)"
    bl_parent_id = "SHOTS_PT_Manager"
    bl_options = {"HIDE_HEADER"}

    def draw(self, context):
        layout = self.layout

        layout.label(text="(addon by idoblenderstuffs)")

# required init stuffs

classes = [SHOTS_OT_JumpLeft, SHOTS_OT_JumpRight, SHOTS_PT_Manager, SHOTS_PT_Control, SHOTS_PT_EditContainer, SHOTS_PT_ShotList, SHOTS_PT_Edit, SHOTS_PT_Advanced, SHOTS_PT_Credit, SHOTS_OT_ChangeName, SHOTS_OT_CreateMarkers, SHOTS_OT_ShotButton, SHOTS_OT_CreateShot, SHOTS_OT_SetStartHere, SHOTS_OT_SetEndHere, SHOTS_OT_DeleteShot, SHOTS_OT_RenderShot]


def register():
    wm = bpy.types.WindowManager
    wm.shots_status = StringProperty(name="Root collection")
    wm.current_shot = StringProperty(name="Current shot")
    wm.clamp_shot = BoolProperty(name="Clamp to current shot")
    wm.loop_clamp_shot = BoolProperty(name="Loop clamped shot")
    wm.last_start = IntProperty()
    wm.last_end = IntProperty()

    wm.select_shot = IntProperty(name="", default = 0, min = 0, update=select_shot_update)
    wm.shot_selected = StringProperty(name="")
    wm.shot_selected_idx = IntProperty()

    wm.shot_amount = IntProperty()
    shot_list_filter_items = [
        ("ACTIVE", "Active only", "", 1),
        ("INACTIVE", "Inactive only", "", 2),
        ("ALL", "All shots", "", 3),
    ]
    wm.shot_list_filter = EnumProperty(name="Filter", items=shot_list_filter_items)

    wm.edit_name = StringProperty(name="")

    wm.edit_start = IntProperty(name="Start", default = 0, update=edit_start_update)
    wm.edit_end = IntProperty(name="End", default = 0, update=edit_end_update)

    wm.enable_search = BoolProperty(name="Enable search", default = 1, description="Disables most of the addon. Is used for getting better performance while working on a single shot.")
    wm.disable_edit = BoolProperty(name="Disable edit shot menu", description="Disables everything in the Edit Shot menu, as they can hurt performance while not being required to use the addon. You can manually edit the collection names instead.")
    update_timing_items = [
        ("PRE", "Pre frame update", "", 1),
        ("POST", "Post frame update", "", 2),
        ("HYBRID", "Pre in render, post in viewport", "", 3)
    ]
    wm.update_timing = EnumProperty(name="Update timing", items=update_timing_items, default = 3, description="Determines when the addon applies which collections are on/off, before the rest of the frame update, or after it. Pre can cause crashes when doing things like switching scenes, but post will cause a glitched frame at the start of each shot, which isn't good for the render.")
    wm.is_rendering = BoolProperty(default=False)

    wm.old_project_start = IntProperty()
    wm.old_project_end = IntProperty()
    wm.is_rendering_single = BoolProperty()

    for cls in classes:
        bpy.utils.register_class(cls)

    bpy.app.handlers.frame_change_pre.append(frame_update_pre)
    bpy.app.handlers.frame_change_post.append(frame_update_post)

    bpy.app.handlers.render_pre.append(on_render_pre)
    bpy.app.handlers.render_post.append(on_render_post)

def unregister():
    for cls in classes:
        bpy.utils.unregister_class(cls)

    bpy.app.handlers.frame_change_pre.remove(frame_update_pre)
    bpy.app.handlers.frame_change_post.remove(frame_update_post)

    bpy.app.handlers.render_pre.remove(on_render_pre)
    bpy.app.handlers.render_post.remove(on_render_post)

    wm = bpy.types.WindowManager
    del wm.shots_status
    del wm.current_shot
    del wm.clamp_shot
    del wm.loop_clamp_shot
    del wm.last_start
    del wm.last_end
