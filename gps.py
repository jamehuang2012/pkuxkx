import sqlite3
from collections import deque
import argparse

def generate_path(start_room_id, end_room_id):
    # Connect to the SQLite database
    conn = sqlite3.connect('game_world.db')  # Replace with your actual database file
    cursor = conn.cursor()

    print (start_room_id,end_room_id)
    # SQL query to fetch all exits from the current room
    query = """
    SELECT
        l.direction,
        l.destination_room_id
    FROM
        links l
    WHERE
        l.room_id = ?
    """

    # Initialize a queue for BFS and a dictionary to track visited rooms and paths
    queue = deque([(start_room_id, [])])  # Each element is a tuple (current_room_id, path_so_far)
    visited = {start_room_id: []}  # Dictionary to track visited rooms and the path to them

    # Perform BFS
    while queue:
        current_room_id, path_so_far = queue.popleft()

        # If we've reached the end room, return the path as a semicolon-separated string
        if current_room_id == end_room_id:
            conn.close()
            return ";".join(path_so_far)

        # Fetch all connected rooms from the current room
        cursor.execute(query, (current_room_id,))
        exits = cursor.fetchall()

        for direction, destination_room_id in exits:
            if destination_room_id not in visited:
                # Add the new room and its path to the queue and visited dictionary
                new_path = path_so_far + [direction]
                queue.append((destination_room_id, new_path))
                visited[destination_room_id] = new_path

    # If no path was found, return a message indicating so
    conn.close()
    return "No path found from room {} to room {}".format(start_room_id, end_room_id)

def get_room(name, area, exits, desc=None):
    # Connect to the SQLite database
    conn = sqlite3.connect('game_world.db')
    cursor = conn.cursor()

    # Fetch all rooms with the same name and area
    query_select = """
    SELECT room_id, exits
    FROM Rooms
    WHERE name = ? AND area = ?
    """
    cursor.execute(query_select, (name, area))
    existing_rooms = cursor.fetchall()

    # Prepare to return a list of room IDs
    room_ids = []

    # Check if any existing room has the same exits (order-independent)
    new_exits_set = set(exits.split(';'))
    for room_id, existing_exits in existing_rooms:
        existing_exits_set = set(existing_exits.split(';'))
        if new_exits_set == existing_exits_set:
            room_ids.append(room_id)

    # Close the database connection
    conn.close()

    # Return the list of matching room IDs
    return room_ids
def get_room_id_list_by_name_area(name=None, area=None):
    conn = sqlite3.connect('game_world.db')
    cursor = conn.cursor()

    query = "SELECT room_id FROM Rooms WHERE 1=1"

    conditions = []
    parameters = []

    if name:
        conditions.append("name = ?")
        parameters.append(name)

    if area:
        conditions.append("area = ?")
        parameters.append(area)

    if conditions:
        query += " AND " + " AND ".join(conditions)

    cursor.execute(query, tuple(parameters))
    room_ids = cursor.fetchall()

    conn.close()

    return [row[0] for row in room_ids]

def main():
    parser = argparse.ArgumentParser(description="Room path finder")
    parser.add_argument('--locate', nargs=2, metavar=('name', 'area'),
                        help='Locate room with the specified name, area.')
    parser.add_argument('--get-room', nargs=4, metavar=('name', 'desc', 'area','exits'),
                        help='Add a room with the specified room_id, name, desc, area and exits.')
    parser.add_argument('--get-path', nargs=2, metavar=('start_id', 'end_id'),
                        help='Get path with the specified start_room_id, end_room_id')

    args = parser.parse_args()

    if args.locate:
        name, area = args.locate
        room_ids = get_room_id_list_by_name_area(name, area)
        #print(f"Room IDs with name '{name}' and area '{area}': {room_ids}")
        print (room_ids)

    if args.get_room:
        name, desc, area, exits = args.get_room

        room_ids = get_room(name,area,exits,desc)
    
        print (room_ids)

    if args.get_path:
        start_id = int(args.get_path[0])
        end_id = int(args.get_path[1])

        path = generate_path(start_id, end_id)
        print (path)

if __name__ == "__main__":
    main()
