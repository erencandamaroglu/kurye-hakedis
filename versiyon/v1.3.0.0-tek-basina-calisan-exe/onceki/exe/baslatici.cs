// KuryeHakedis.exe: yanındaki python\pythonw.exe ile app\main.py dosyasını açar.
using System;
using System.Diagnostics;
using System.IO;
using System.Reflection;
using System.Windows.Forms;

[assembly: AssemblyTitle("Kurye Hakediş")]
[assembly: AssemblyProduct("Kurye Hakediş")]
[assembly: AssemblyDescription("Kurye Hakediş programını açar")]
[assembly: AssemblyVersion("1.0.0.0")]

static class Baslatici
{
    [STAThread]
    static void Main()
    {
        string klasor = AppDomain.CurrentDomain.BaseDirectory;
        string python = Path.Combine(klasor, "python", "pythonw.exe");
        string program = Path.Combine(klasor, "app", "main.py");
        if (!File.Exists(python) || !File.Exists(program))
        {
            MessageBox.Show("Program dosyaları bulunamadı.\n\nKuryeHakedis.exe dosyasını tek başına taşımayın; " +
                            "app ve python klasörleriyle aynı yerde durmalı.",
                            "Kurye Hakediş", MessageBoxButtons.OK, MessageBoxIcon.Error);
            return;
        }
        ProcessStartInfo bilgi = new ProcessStartInfo(python, "\"" + program + "\"");
        bilgi.WorkingDirectory = klasor;
        bilgi.UseShellExecute = false;
        Process.Start(bilgi);
    }
}
