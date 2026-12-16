import zmq

class SimServer:
    def __init__(self, trainer, port=5555):
        self.trainer = trainer
        self.port = port

    def _serialize_world(self):
        world = self.trainer.world

        organisms_data = [
            {
                "id": org.id,
                "x": org.x,
                "y": org.y,
                "energy": org.energy,
                "age": org.age,
            }
            for org in world.organisms
        ]
        
        return {
            "width": world.width,
            "height": world.height,
            "grid": world.world_grid,
            "organisms": organisms_data
        }

    def run(self):
        context = zmq.Context()
        socket = context.socket(zmq.REP)
        socket.bind(f"tcp://127.0.0.1:{self.port}")
        socket.setsockopt(zmq.RCVTIMEO, 500)
        print(f"Engine server listening on port {self.port}...")

        running = True
        try:
            while running:
                try:
                    msg = socket.recv_string()
                except zmq.Again:
                    continue
                if msg == "STEP":
                    self.trainer.step()
                    socket.send_json(self._serialize_world())
                elif msg == "STATE":
                    socket.send_json(self._serialize_world())
                elif msg == "STOP":
                    socket.send_json({"status": "stopped"})
                    running = False
                else:
                    socket.send_json({"error": f"Unknown command: {msg}"})
        except KeyboardInterrupt:
            print("stop")
        finally:
            socket.close()
            context.term()