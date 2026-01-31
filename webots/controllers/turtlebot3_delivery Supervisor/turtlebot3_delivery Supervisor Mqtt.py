from controller import Supervisor

robot = Supervisor()

# --- HARD-CODED CONFIGURATION ---
X_ORIGIN_FLOOR = -14.225 
Y_ORIGIN_FLOOR = -5.225 
MAP_ROWS = 61
MAP_COLS = 76 
RES = 0.1

def get_grid_coords(x, y):
    col = int((x - X_ORIGIN_FLOOR) / RES)
    row = int((y - Y_ORIGIN_FLOOR) / RES)
    return row, col

def parse_scene_tree():
    print("Starting Scan for all 'wall' variations...")
    
    # Initialize map with 0s
    abstract_map = [[0 for _ in range(MAP_COLS)] for _ in range(MAP_ROWS)]
    
    root_children = robot.getRoot().getField("children")
    
    for i in range(root_children.getCount()):
        node = root_children.getMFNode(i)
        node_name = node.getTypeName() # e.g., "Solid" or "Wall"
        def_name = node.getDef()       # e.g., "wall(101)"

        # NEW LOGIC: Check if the word 'wall' is in the DEF name or the Type name
        is_a_wall = "wall" in def_name.lower() or "wall" in node_name.lower()

        if is_a_wall:
            trans_field = node.getField("translation")
            size_field = node.getField("size")
            
            if trans_field and size_field:
                trans = trans_field.getSFVec3f()
                size = size_field.getSFVec3f()
                
                # Calculate the footprint boundaries (Z-up: X and Y are floor)
                min_x = trans[0] - size[0]/2
                max_x = trans[0] + size[0]/2
                min_y = trans[1] - size[1]/2
                max_y = trans[1] + size[1]/2

                # Convert boundaries to grid indices
                r_start, c_start = get_grid_coords(min_x, min_y)
                r_end, c_end = get_grid_coords(max_x, max_y)

                # Fill the array with 1s
                for r in range(max(0, r_start), min(MAP_ROWS, r_end + 1)):
                    for c in range(max(0, c_start), min(MAP_COLS, c_end + 1)):
                        abstract_map[r][c] = 1
                
                print(f"Detected and Mapped: {def_name}")

    print("--- SCAN COMPLETE ---")
    # Print in a clean format for copying
    print("abstract_hall_map = [")
    for row in abstract_map:
        print(f"    {row},")
    print("]")

parse_scene_tree()