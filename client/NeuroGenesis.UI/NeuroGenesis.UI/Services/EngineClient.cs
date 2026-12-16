using NetMQ.Sockets;
using System;
using System.Collections.Generic;
using System.Text;
using System.Text.Json.Serialization;
using NetMQ;
using NetMQ.Sockets;
using System.Text.Json;
using System.Diagnostics;

namespace NeuroGenesis.UI.Services
{
    public class OrganismData
    {
        [JsonPropertyName("id")]
        public string Id { get; set; }

        [JsonPropertyName("x")]
        public int X { get; set; }

        [JsonPropertyName("y")]
        public int Y { get; set; }

        [JsonPropertyName("energy")]
        public double Energy { get; set; }

        [JsonPropertyName("age")]
        public int Age { get; set; }
    }
    public class WorldState
    {
        [JsonPropertyName("width")]
        public int Width { get; set; }
        [JsonPropertyName("height")]
        public int Height { get; set; }
        [JsonPropertyName("grid")]
        public int[][] Grid { get; set; } = [];
        [JsonPropertyName("organisms")]
        public List<OrganismData> Organisms { get; set; } = [];
    }
    public class EngineClient : IDisposable
    {
        private readonly RequestSocket _socket;
        public EngineClient(string address = "tcp://127.0.0.1:5555")
        {
            _socket = new RequestSocket();
            _socket.Connect(address);
        }

        public WorldState Step() => SendCommand("STEP");
        public WorldState? GetState() => SendCommand("STATE");

        public void Stop()
        {
            _socket.SendFrame("STOP");
            _socket.ReceiveFrameString(); 
        }

        private WorldState SendCommand(string command)
        {
            Debug.WriteLine("TEST");
            _socket.SendFrame(command);
            string json = _socket.ReceiveFrameString();
            return JsonSerializer.Deserialize<WorldState>(json);
        }
        public void Dispose()
        {
            _socket.Dispose();
        }
    }
}
