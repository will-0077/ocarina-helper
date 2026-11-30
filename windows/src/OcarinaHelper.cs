// 时之笛辅助器 Windows 启动器
// 用 csc.exe 编译，依赖 WebView2（NuGet: Microsoft.Web.WebView2）
using System;
using System.Drawing;
using System.IO;
using System.Threading.Tasks;
using System.Windows.Forms;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

[assembly: System.Reflection.AssemblyTitle("时之笛辅助器")]
[assembly: System.Reflection.AssemblyProduct("Ocarina Helper")]
[assembly: System.Reflection.AssemblyVersion("1.0.0.0")]
[assembly: System.Reflection.AssemblyFileVersion("1.0.0.0")]

namespace OcarinaHelper
{
    internal static class Program
    {
        [STAThread]
        private static void Main()
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new MainForm());
        }
    }

    internal sealed class MainForm : Form
    {
        private readonly WebView2 _webView;

        public MainForm()
        {
            Text = "时之笛辅助器";
            Width = 1280;
            Height = 860;
            StartPosition = FormStartPosition.CenterScreen;
            BackColor = Color.FromArgb(0x10, 0x14, 0x1C);

            _webView = new WebView2 { Dock = DockStyle.Fill };
            Controls.Add(_webView);
            Load += async delegate { await InitWebView(); };
        }

        private async Task InitWebView()
        {
            try
            {
                string userData = Path.Combine(
                    Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),
                    "OcarinaHelper", "WebView2");
                CoreWebView2Environment env = await CoreWebView2Environment.CreateAsync(null, userData);
                await _webView.EnsureCoreWebView2Async(env);

                string wwwDir = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "www");
                _webView.CoreWebView2.SetVirtualHostNameToFolderMapping(
                    "app.ocarinahelper", wwwDir, CoreWebView2HostResourceAccessKind.Allow);
                _webView.CoreWebView2.Settings.AreDefaultContextMenusEnabled = false;
                _webView.CoreWebView2.Settings.AreDevToolsEnabled = false;
                _webView.CoreWebView2.Settings.IsStatusBarEnabled = false;
                _webView.CoreWebView2.Navigate("https://app.ocarinahelper/index.html");
            }
            catch (Exception ex)
            {
                MessageBox.Show(this,
                    "初始化 WebView2 失败：\n" + ex.Message +
                    "\n\n请确认系统已安装 Microsoft Edge WebView2 运行时。",
                    "时之笛辅助器", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }
    }
}
