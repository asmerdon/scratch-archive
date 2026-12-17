// Tiny offline web server + browser opener. Serves ..\site and ..\raw on localhost only.
// Build: tools\build-launcher.bat (uses the C# compiler that ships with Windows).
using System; using System.Collections.Generic; using System.Diagnostics; using System.IO; using System.Net; using System.Threading; using System.Windows.Forms; using System.Drawing;
static class Launcher {
  static readonly Dictionary<string,string> Mime = new Dictionary<string,string>(StringComparer.OrdinalIgnoreCase){
    {".html","text/html; charset=utf-8"},{".css","text/css; charset=utf-8"},{".js","text/javascript; charset=utf-8"},{".json","application/json; charset=utf-8"},
    {".png","image/png"},{".gif","image/gif"},{".jpg","image/jpeg"},{".svg","image/svg+xml"},{".ico","image/x-icon"},{".wav","audio/wav"},{".mp3","audio/mpeg"},{".mp4","video/mp4"},{".webm","video/webm"},{".webp","image/webp"},{".vtt","text/vtt"},{".txt","text/plain; charset=utf-8"}};
  static string root;
  [STAThread] static void Main(string[] args) {
    root = Path.GetFullPath(AppDomain.CurrentDomain.BaseDirectory);
    int port = 8311; bool quiet = args.Length > 0 && args[0] == "--no-browser";
    string url = "http://localhost:" + port + "/";
    var l = new HttpListener(); l.Prefixes.Add(url);
    try { l.Start(); } catch (HttpListenerException) { if (!quiet) Process.Start(url); return; } // already running
    var t = new Thread(() => { while (l.IsListening) { try { var c = l.GetContext(); ThreadPool.QueueUserWorkItem(_ => Handle(c)); } catch { } } }); t.IsBackground = true; t.Start();
    if (!quiet) Process.Start(url);
    var icon = new NotifyIcon { Icon = SystemIcons.Application, Text = "Scratch Archive (running)", Visible = true };
    var menu = new ContextMenu(); menu.MenuItems.Add("Open", (s, e) => Process.Start(url)); menu.MenuItems.Add("Exit", (s, e) => { icon.Visible = false; l.Stop(); Application.Exit(); });
    icon.ContextMenu = menu; icon.DoubleClick += (s, e) => Process.Start(url); Application.Run();
  }
  static void Handle(HttpListenerContext c) {
    var r = c.Response;
    try {
      string p = Uri.UnescapeDataString(c.Request.Url.AbsolutePath).TrimStart('/');
      string baseDir = Path.Combine(root, p.StartsWith("raw/") ? "raw" : "site"); if (p.StartsWith("raw/")) p = p.Substring(4);
      if (p == "" || p.EndsWith("/")) p += "index.html";
      string f = Path.GetFullPath(Path.Combine(baseDir, p));
      if (!f.StartsWith(baseDir + Path.DirectorySeparatorChar, StringComparison.OrdinalIgnoreCase) || !File.Exists(f)) { r.StatusCode = 404; return; }
      string m; r.ContentType = Mime.TryGetValue(Path.GetExtension(f), out m) ? m : "application/octet-stream";
      // Pages may only talk to this server: nothing is ever fetched from the internet.
      r.Headers["Content-Security-Policy"] = "default-src 'self' 'unsafe-inline' 'unsafe-eval' data: blob:"; r.Headers["Cache-Control"] = "no-cache"; r.Headers["Accept-Ranges"] = "bytes";
      using (var s = File.Open(f, FileMode.Open, FileAccess.Read, FileShare.ReadWrite)) {
        long a = 0, b = s.Length - 1; string h = c.Request.Headers["Range"];
        if (h != null && h.StartsWith("bytes=") && h.IndexOf(',') < 0) {
          var q = h.Substring(6).Split('-'); long x;
          if (q[0] == "") { if (long.TryParse(q[1], out x)) a = Math.Max(0, s.Length - x); } else { long.TryParse(q[0], out a); if (q[1] != "" && long.TryParse(q[1], out x)) b = Math.Min(b, x); }
          if (a > b) { r.StatusCode = 416; return; }
          r.StatusCode = 206; r.Headers["Content-Range"] = "bytes " + a + "-" + b + "/" + s.Length;
        }
        long left = b - a + 1; r.ContentLength64 = left; s.Position = a; var buf = new byte[65536]; int n;
        while (left > 0 && (n = s.Read(buf, 0, (int)Math.Min(buf.Length, left))) > 0) { r.OutputStream.Write(buf, 0, n); left -= n; }
      }
    } catch { } finally { try { r.Close(); } catch { } }
  }
}
