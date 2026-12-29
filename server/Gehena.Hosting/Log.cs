using System;

namespace Gehena.Hosting;

public static class Log
{
    public static void Info(string text) => Console.WriteLine($"{DateTime.UtcNow:HH:mm:ss.fff} {text}");
    public static void Error(string text, Exception e) => Console.Error.WriteLine($"{DateTime.UtcNow:HH:mm:ss.fff} ERRO {text}: {e.GetType().Name}: {e.Message}");
}
