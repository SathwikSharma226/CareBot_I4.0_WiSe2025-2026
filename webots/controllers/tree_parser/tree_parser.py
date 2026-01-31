from controller import Supervisor
import os

robot = Supervisor()

def parse_scene_tree():
    # 1. Dynamically find the RectangleArena for origins and size
    arena = robot.getFromDef("rectangle arena")
    if not arena:
        # Fallback: search by Type Name
        root_children = robot.getRoot().getField("children")
        for i in range(root_children.getCount()):
            if root_children.getMFNode(i).getTypeName() == "RectangleArena":
                arena = root_children.getMFNode(i)
                break
    
    if not arena:
        print("Error: RectangleArena not found. Cannot determine start position.")
        return

    # 2. Extract Floor Data
    arena_trans = arena.getField("translation").getSFVec3f()
    floor_size = arena.getField("floorSize").getSFVec2f() # [Width, Length]
    
    # Calculate corner start positions (Z-up: X and Y are floor)
    X_START = arena_trans[0] - (floor_size[0] / 2)
    Y_START = arena_trans[1] - (floor_size[1] / 2)
    
    # Grid dimensions
    TILES_X = 30
    TILES_Y = 40
    STEP_X = floor_size[0] / TILES_X
    STEP_Y = floor_size[1] / TILES_Y

    # 3. Initialize Map
    abstract_hall_map = [[0 for _ in range(TILES_X)] for _ in range(TILES_Y)]
    
    root_children = robot.getRoot().getField("children")
    search_terms = ["wall", "armchair", "sofa", "couch", "chair"]

    for i in range(root_children.getCount()):
        node = root_children.getMFNode(i)
        if node == arena: continue # Skip the floor itself
        
        node_name = node.getTypeName().lower()
        def_name = node.getDef().lower()

        if any(term in def_name or term in node_name for term in search_terms):
            trans_field = node.getField("translation")
            size_field = node.getField("size") or node.getField("boxSize")
            
            if trans_field and size_field:
                trans = trans_field.getSFVec3f()
                size = size_field.getSFVec3f()
                
                # Boundary conversion to tile indices
                min_x, max_x = trans[0] - size[0]/2, trans[0] + size[0]/2
                min_y, max_y = trans[1] - size[1]/2, trans[1] + size[1]/2

                col_start = int((min_x - X_START) / STEP_X)
                col_end = int((max_x - X_START) / STEP_X)
                row_start = int((min_y - Y_START) / STEP_Y)
                row_end = int((max_y - Y_START) / STEP_Y)

                for r in range(max(0, row_start), min(TILES_Y, row_end + 1)):
                    for c in range(max(0, col_start), min(TILES_X, col_end + 1)):
                        abstract_hall_map[r][c] = 1

    # 4. Write to Text File and Close
    # The file will be created in the same folder as this script
    file_path = "map_output.txt"
    try:
        with open(file_path, "w") as f:
            f.write("abstract_hall_map = [\n")
            for row in abstract_hall_map:
                f.write(f"    {row},\n")
            f.write("]\n")
        print(f"Success: Map saved to {os.path.abspath(file_path)}")
    except Exception as e:
        print(f"Error writing to file: {e}")

parse_scene_tree()