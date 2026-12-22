from .region import Region


class Campaign:
    def __init__(self, campaign_id: str, name: str, playable: bool,
                 starting_room: str, story_regions: set[str]):
        self.id = campaign_id
        self.name = name
        self.playable = playable
        self.starting_room = starting_room
        self.story_regions = story_regions

        self.reachable_regions: set[str] = set()
        self.region_views: dict[str, Region.View] = {}

        self.connections: dict[str, tuple[str, str]] = {}

    def create_views(self, regions: dict[str, Region]):
        if self.starting_room.startswith("GATE"):
            starting_region_id = None
            for region in regions.values():
                if self.starting_room in region.gates:
                    starting_region_id = region.id
                    break
        else:
            starting_region_id = self.starting_room.split("_")[0]

        if not starting_region_id or starting_region_id not in regions:
            return

        queue = [(self.starting_room, starting_region_id)]
        visited = set()

        while queue:
            room, region_id = queue.pop(0)
            region = regions.get(region_id)

            if region_id in visited or not region:
                continue

            visited.add(region_id)
            view = region.create_view(self, room)
            self.region_views[region_id] = view

            connected_regions = view.get_connected_regions_with_gates()
            for gate_id, connected_region_id in connected_regions:
                self.connections[gate_id] = (region_id, connected_region_id)
                queue.append((gate_id, connected_region_id))

        self.reachable_regions = visited



    def __hash__(self) -> int:
        return hash(self.id)

