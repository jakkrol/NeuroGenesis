using Avalonia;
using Avalonia.Media.Imaging;
using Avalonia.Platform;
using CommunityToolkit.Mvvm.ComponentModel;
using CommunityToolkit.Mvvm.Input;
using NeuroGenesis.UI.Services;
using System;
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Threading.Tasks;

namespace NeuroGenesis.UI.ViewModels;

public partial class MainViewModel : ViewModelBase
{
    private readonly EngineClient _client = new();
    [ObservableProperty]
    private string _status = "Gotowy";

    [ObservableProperty]
    private WriteableBitmap? _worldMap;

    [RelayCommand]
    private async Task NextStepAsync()
    {
        var state = await Task.Run(() => _client.Step());
        if(state != null)
        {
            WorldMap = RenderSim(state);
            Debug.WriteLine($"Odebrano planszę: {state.Grid}");
        }
    }

    private static WriteableBitmap RenderSim(WorldState state)
    {
        int w = state.Width;
        int h = state.Height;
        byte[] pixels = new byte[w * h * 4];

        Debug.WriteLine("Orgs count: " + state.Organisms.Count);

        for (int x = 0; x < w; x++)
        {
            for (int y = 0; y < h; y++)
            {
                int cell = state.Grid[x][y];

                (byte r, byte g, byte b) = cell switch
                {
                    1 => ((byte)231, (byte)76, (byte)60),  // FOOD
                    9 => ((byte)30, (byte)30, (byte)30),  // ORGANISM
                    2 => ((byte)155, (byte)89, (byte)182), // POISON
                    _ => ((byte)46, (byte)204, (byte)113)  // EMPTY
                };

                int idx = (y * w + x) * 4;
                pixels[idx + 0] = b;
                pixels[idx + 1] = g;
                pixels[idx + 2] = r;
                pixels[idx + 3] = 255;
            }
        }

        var bitmap = new WriteableBitmap(
            new PixelSize(w, h),
            new Vector(96, 96),
            PixelFormat.Bgra8888,
            AlphaFormat.Opaque);

        using (var fb = bitmap.Lock())
        {
            Marshal.Copy(pixels, 0, fb.Address, pixels.Length);
        }

        return bitmap;

        //for(int i = 0; i < h-1; i++)
        //{
        //    for(int j = 0; j < w-1; j++)
        //    {
        //        Debug.Write(state.Grid[j][i]);
        //    }
        //    Debug.WriteLine("");
        //}
    }
}
