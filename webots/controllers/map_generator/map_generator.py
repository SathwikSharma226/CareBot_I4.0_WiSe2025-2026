from controller import Supervisor

# 1. Initialize Supervisor
robot = Supervisor()
timestep = int(robot.getBasicTimeStep())

# 2. Get reference to the SCANNER robot's translation field
scanner_node = robot.getSelf()
trans_field = scanner_node.getField("translation")

# 3. Define Map Bounds (Adjust these to match your specific floor size)
# Based on your Proto, we want to scan the horizontal plane (X and Z)
WORLD_LENGTH_X = 10.0  # Total length along X-axis
WORLD_WIDTH_Z = 0.2   # Total width along Z-axis
RESOLUTION = 0.5       # 10cm per cell
SCAN_HEIGHT_Y = 6.0    # Height at which to scan (must intersect the walls)

def generate_map():
    abstract_hall_map = []
    
    # Calculate grid dimensions: Rows are Z-axis, Cols are X-axis
    rows = int(SCAN_HEIGHT_Y / RESOLUTION)
    cols = int(WORLD_LENGTH_X / RESOLUTION)
    
    # Starting coordinates (assuming 0,0 is the center of the world)
    start_x = -(SCAN_HEIGHT_Y / 2)
    start_z = -(WORLD_WIDTH_Z / 2)

    print(f"Starting Scan: {rows} rows (Z) x {cols} columns (X)...")

    for r in range(rows):
        current_row = []
        # Calculate current Z coordinate for this row
        z = start_z + (r * RESOLUTION)
        
        for c in range(cols):
            # Calculate current X coordinate for this column
            x = start_x + (c * RESOLUTION)
            
            # Teleport the scanner [X, Y (height), Z]
            trans_field.setSFVec3f([x, WORLD_WIDTH_Z, z])
            
            # Step physics to allow collision detection
            robot.step(timestep)
            
            # Check for contact points with walls (which are now Solid nodes)
            if len(scanner_node.getContactPoints()) > 0:
                current_row.append(1)  # Obstacle detected
            else:
                current_row.append(0)  # Clear floor
        
        abstract_hall_map.append(current_row)
        # Progress indicator
        if r % 10 == 0:
            print(f"Progress: {int((r/rows)*100)}% (Row {r}/{rows})")

    # Final array output
    print("--- SCAN COMPLETE: COPY THE ARRAY BELOW ---")
    print(abstract_hall_map)

# Run the generator
generate_map()