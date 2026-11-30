# 时之笛辅助器 (Ocarina Helper)

《塞尔达传说：时之笛 重制版》地图辅助器：全部区域与迷宫地图、缩放浏览、多层迷宫分层显示，标记宝箱、黄金蜘蛛证明、剧情重要物品等 295 个点位，支持中文说明与收集进度记录。

## 在线使用与下载

- **网页版（免安装，手机/电脑浏览器直接打开）**：https://6tixmn4myqnvs.ok.kimi.link
- **安装包（Windows / 安卓 APK）**：见 [Releases](https://github.com/will-0077/ocarina-helper/releases)

三端形态：

- **网页版** `app/` — 纯静态 Web 应用（`npm run dev` 启动本地服务器）
- **Windows** `windows/` — WebView2 启动器（C#，csc.exe 编译）+ Inno Setup 安装程序
- **安卓** `android/` — Kotlin WebView 壳，Gradle 构建 APK

## 功能

- 20 个世界区域 + 12 个迷宫，共 60 张楼层图
- 多层迷宫（如水之神殿 3F/2F/1F/B1）楼层切换；部分区域支持少年/青年时代切换
- 295 个标记：宝箱 73、黄金蜘蛛 100、剧情重要物品 38，另有心之碎片、空瓶、大妖精之泉等
- 类别筛选、中文解法说明、收集打勾（localStorage 持久化）
- 地图图片运行时联网加载，不随安装包分发

## 构建

### 安卓

```sh
cd android
# 先同步网页资源到 assets
cp -r ../app/index.html ../app/style.css ../app/app.js app/src/main/assets/www/
mkdir -p app/src/main/assets/www/data && cp ../app/data/atlas.* app/src/main/assets/www/data/
# 注意：gradle-wrapper.jar 为二进制文件未入库，
# 请先安装 Gradle 8.11.1 并用 `gradle wrapper` 生成，或直接使用 `gradle assembleDebug`
./gradlew assembleDebug
```

### Windows

```sh
# 需要 WebView2 NuGet 包（Microsoft.Web.WebView2）与 Inno Setup 6
csc -target:winexe -r:Microsoft.Web.WebView2.Core.dll -r:Microsoft.Web.WebView2.WinForms.dll src/OcarinaHelper.cs
ISCC windows/installer.iss
```

## 数据来源与许可

- 地图与收集品坐标数据来自开源项目 [Ocarina-Atlas](https://github.com/antonioalvromero/Ocarina-Atlas) 与 [oot-remake-map](https://github.com/lucasriondel/oot-remake-map)（GNU AGPL-3.0），地图图片版权归原作者及 Nintendúo 所有，本应用仅在运行时联网加载。
- 宝箱与重要物品的中文标注为项目原创。
- 本项目代码以 GNU AGPL-3.0 协议发布。
- 非商业粉丝作品，与任天堂无关。《塞尔达传说：时之笛》相关名称与素材版权归 Nintendo 所有。
