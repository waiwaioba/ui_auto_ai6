# Web UI 自动化测试框架

基于 **Python 3.11 + Playwright（同步 API）+ Pytest + Allure + Loguru** 的 Web UI 自动化测试框架，采用 POM 页面对象模型。默认使用**有头 Chromium**，运行过程可见。当前已包含 SauceDemo 用户登录用例 **TC001**、购物车用例 **Cart001**、商品下单用例 **Order001** 和商品下单异常用例 **Order002**。

> 当前业务范围：用户登录（TC001）、购物车（Cart001）、商品下单（Order001）、商品下单异常（Order002）。其他业务模块确定后，再按同样的页面对象、Fixture 和用例约定扩展。

## 设计概览

| 层 | 职责 |
| --- | --- |
| `testcases` | 按业务模块组织用例；只表达业务步骤与断言，不写选择器和底层操作 |
| `pages` | 具体页面声明定位器并封装业务动作；`BasePage` 提供通用 POM 能力 |
| `common` | 浏览器生命周期、操作封装、公共断言、截图、日志、路径与配置，不含业务知识 |
| `fixtures` | 管理 Playwright、Browser、Context、Page、登录态和页面对象；用例不自行创建或关闭浏览器 |
| `testdata` | 业务数据文件与可选登录存储状态 |

资源生命周期：

1. 每个测试会话启动一次 Playwright 和有头 Chromium，退出时保证关闭。
2. 每个测试默认使用独立的 BrowserContext 和 Page，结束时关闭，Cookie、缓存和页面状态互不影响。
3. 需要登录态的用例使用 `authenticated_page`，从 `storage_state` 文件恢复登录态，无需在每个用例里重新登录。
4. 用例失败且页面仍存在时，在清理页面前截图，并把图片附加到 Allure；截图失败不会覆盖原始异常。

## 目录

```text
common/
  paths.py            项目目录和运行产物路径
  settings.py         UI_* 配置、默认值和校验
  browser.py          浏览器/上下文启动、页面关闭、保存登录状态
  actions.py          点击、输入、选择等底层操作（自带自动等待）
  assertions.py       基于 Playwright expect 的公共断言
  screenshots.py      截图保存
  logger.py           Loguru 配置
pages/
  base_page.py        POM 基类
  login_page.py       SauceDemo 登录页面对象
  inventory_page.py   SauceDemo 登录成功后的商品页对象
  cart_page.py        SauceDemo 购物车页面对象
  checkout_information_page.py  结算信息页面对象
  checkout_overview_page.py     订单确认页面对象
  checkout_complete_page.py     订单完成页面对象
  README.md           页面对象约定
fixtures/
  browser.py          settings、browser、context、page、page_factory 等
  auth.py             authenticated_context/page、登录态校验
  pages.py            page_factory 及各业务页面 Fixture
  artifacts.py        用例日志上下文、失败截图和 Allure 附件 Hook
testcases/
  login/test_user_login.py  TC001 用户登录用例
  cart/test_shopping_cart.py  Cart001 购物车用例
  order/test_product_order.py  Order001 商品下单与 Order002 下单异常用例
  README.md           业务用例组织约定
testdata/
  login/tc001_account.json   TC001 使用的 SauceDemo 演示账号
  cart/cart001.json          Cart001 的账号及待校验商品信息
  order/order001.json        Order001 的账号、商品和结算信息
  order/order002.json        Order002 的账号、商品和结算信息
  README.md           测试数据约定
  auth/               登录态目录（真实状态文件不进版本控制）
logs/                 滚动执行日志
reports/              Allure 原始结果、HTML 报告、失败截图
conftest.py           插件注册、日志初始化、Allure 环境信息
pytest.ini            Pytest 和 Allure 配置
run.py                统一执行入口
requirements.txt      固定版本的 Python 直接依赖
```

## 安装

要求 Python 3.11，并在有桌面会话的 Windows 上使用默认有头模式。安装 Allure 报告查看/生成工具还需要 Java 和 Allure CLI 2.x，并确保 `allure` 在 `PATH` 中；Python 依赖不包含 Allure CLI。

PowerShell：

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m playwright install chromium
```

如果 PowerShell 阻止激活脚本，可以不激活虚拟环境，直接使用：

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m playwright install chromium
.\.venv\Scripts\python.exe run.py --base-url https://www.saucedemo.com
```

`requirements.txt` 直接固定了四个依赖：`playwright==1.63.0`、`pytest==9.2.0`、`allure-pytest==2.16.1`、`loguru==0.7.3`。没有引入 `pytest-playwright`，避免两套浏览器 Fixture 争用生命周期。

## 配置

通过环境变量配置，不需要把 `.env` 或账号文件放进项目。

| 环境变量 | 默认值 | 作用 |
| --- | --- | --- |
| `UI_BASE_URL` | 无 | 被测系统根地址，如 `https://www.saucedemo.com`；不设置时不能使用相对导航 |
| `UI_HEADLESS` | `false` | 默认有头；仅 CI 等无法显示界面的环境显式设为 `true` |
| `UI_TIMEOUT_MS` | `10000` | 元素操作和公共断言的默认超时（毫秒） |
| `UI_NAVIGATION_TIMEOUT_MS` | `30000` | 页面导航的默认超时（毫秒） |
| `UI_SLOW_MO` | `0` | 每个浏览器操作的额外放慢毫秒数，便于肉眼观察 |
| `UI_AUTH_STATE` | `testdata/auth/storage_state.json` | 登录存储状态文件；相对路径以项目根目录为基准 |
| `UI_LOG_LEVEL` | `INFO` | Loguru 级别，如 `DEBUG`、`INFO`、`WARNING` |

示例：

```powershell
$env:UI_BASE_URL = "https://www.saucedemo.com"
$env:UI_SLOW_MO = "200"
python run.py
```

配置优先级：`run.py` 命令行参数 > 环境变量 > 默认值。`--base-url` 和 `--headless` 只影响本次执行。URL、超时或布尔值格式错误时，会在启动浏览器前给出明确提示。

## 运行

当前包含 TC001 用户登录用例、Cart001 购物车用例、Order001 商品下单用例和 Order002 商品下单异常用例。使用默认有头 Chromium 执行：

```powershell
# 为当前测试会话指定 SauceDemo 根地址
$env:UI_BASE_URL = "https://www.saucedemo.com"
python run.py

# 推荐：测试完成后自动启动仅本机可访问的 Allure 报告服务并打开浏览器
python run.py --base-url https://www.saucedemo.com --serve

# 也可以指定本地端口；不指定时由 Allure 选择空闲端口
python run.py --base-url https://www.saucedemo.com --serve --port 5055

# 只运行登录模块用例，并实时显示 Pytest/日志输出
python run.py --base-url https://www.saucedemo.com -- -m login -s

# 只运行购物车模块用例
python run.py --base-url https://www.saucedemo.com -- -m cart

# 只运行商品下单模块用例（Order001、Order002）
python run.py --base-url https://www.saucedemo.com -- -m order

# 其余参数交给 Pytest；-- 可以明确分隔 runner 参数和 Pytest 参数
python run.py --base-url https://www.saucedemo.com -- -k tc001

# 仅用于不能显示桌面的环境
python run.py --base-url https://www.saucedemo.com --headless
```

`run.py` 会切换到项目根目录、清理上一轮 Allure 原始结果和旧 HTML 报告、调用 Pytest、保留测试退出码，并在存在结果时调用 Allure CLI。没有收集到用例时按 Pytest 语义返回非零，不生成空报告。

**不要直接双击 `reports/allure-report/index.html`**：以 `file://` 打开时，浏览器会拦截 Allure 对 `widgets/*.json` 的数据请求，页面会一直显示 `Loading...`。应通过本地 HTTP 查看：

```powershell
# 查看已生成的报告（阻塞运行，按 Ctrl+C 结束）
allure open reports/allure-report

# 或在测试运行时使用 runner 的 --serve（仅监听 127.0.0.1）
python run.py --base-url https://www.saucedemo.com --serve
```

也可以直接使用 Pytest；这时只生成 Allure 原始结果，需要自行执行 Allure 命令：

```powershell
$env:UI_BASE_URL = "https://www.saucedemo.com"
python -m pytest -s
allure generate reports/allure-results -o reports/allure-report --clean
allure open reports/allure-report
```

Pytest 默认捕获输出。如果要在终端实时观察 Loguru 操作日志，可使用 `python run.py -- -s`；日志文件始终会写入。

## 报告、日志与截图

- **Allure 原始结果**：`reports/allure-results`，由 `allure-pytest` 生成。
- **Allure HTML 报告**：`reports/allure-report/index.html`。`run.py` 检测到 Allure CLI 时自动生成；CLI 缺失时仍保留原始结果并打印手动生成命令。报告必须经本地 HTTP 服务查看，不能直接双击 `index.html`。
- **失败截图**：`reports/screenshots`，同时作为 PNG 附件写入 Allure。手动截图可调用页面对象的 `screenshot()`。
- **日志**：`logs/ui-tests.log`，UTF-8，10 MB 滚动，保留 14 天并压缩旧文件；同时输出到控制台。日志包含用例标识、开始/结果和操作步骤，不记录输入值，避免密码或令牌泄漏。
- **Allure 环境信息**：浏览器、是否无头、Python/Pytest/Playwright 版本等，不写入目标 URL 或登录状态。

`run.py` 仅清理自己生成的两个报告目录，不会改动 `testdata`、日志或业务代码。
日志、截图和 Allure 报告属于测试产物，可能包含页面内容；需按测试数据的敏感程度控制访问，不要公开提交或分发。

## 登录状态

1. 使用真实的界面登录流程完成登录，然后调用公共方法保存当前上下文状态：

   ```python
   from fixtures.auth import save_storage_state

   save_storage_state(page)  # 默认写入 testdata/auth/storage_state.json
   ```

   TC001 每次都在新 Context 中实际登录；后续模块如需复用登录态，可在真实登录成功后保存并在 `authenticated_page` 中加载。

2. 用例请求 `authenticated_page`，并用它构造页面对象。存储状态会在新 Context 中加载。
3. 默认路径不存在时，使用该 Fixture 的用例会带原因跳过；显式设置了 `UI_AUTH_STATE` 但文件不存在或格式无效时，则在前置阶段报配置错误。
4. 登录态文件可能包含有效会话，已被 `.gitignore` 排除，不要提交、截图或写入日志。登录过期后需要重新生成。

## 扩展业务页面与用例

用户登录（`testcases/login/test_user_login.py`）、购物车（`testcases/cart/test_shopping_cart.py`）和商品下单（`testcases/order/test_product_order.py`，包含正常下单与取消订单两个场景）是完整的落地示例。以下是新增其他业务模块时的结构示意；实际定位器必须来自目标页面，不使用猜测的地址或元素。

### 1. 新增页面对象

在 `pages` 中新建文件，继承 `BasePage`。选择器只在这个类中声明；把操作组合成有业务含义的方法：

```python
from playwright.sync_api import Locator

from pages.base_page import BasePage


class ExamplePage(BasePage):
    def __init__(self, page, *, base_url: str | None = None) -> None:
        super().__init__(page, base_url=base_url)
        self._heading = page.get_by_role("heading", level=1)

    def open(self) -> None:
        self.goto("/")

    @property
    def heading(self) -> Locator:
        return self._heading
```

页面动作优先写类的方法，并调用 `self.actions` 或继承来的 `goto()`；不要用固定 `sleep`，Playwright 会自动等待。需要暴露给断言的定位目标应通过有明确名称的属性或方法提供，不要在 `testcases` 中重新拼选择器。

### 2. 新增页面 Fixture

在 `fixtures/pages.py` 中增加 Fixture，由它创建页面对象。普通页面使用 `page`；登录后页面使用 `authenticated_page`：

```python
import pytest

from pages.example_page import ExamplePage


@pytest.fixture
def example_page(page_factory):
    return page_factory(ExamplePage)
```

也可以显式构造：`ExamplePage(page, base_url=settings.base_url)`。需要登录态的页面改成依赖 `authenticated_page`，并同样传入 `settings.base_url`。

### 3. 新增业务用例

建议按业务模块放置，例如 `testcases/<module>/test_<feature>.py`。测试只依赖页面 Fixture 和公共断言：

```python
import allure

from common.assertions import assert_visible


@allure.feature("<业务模块>")
def test_example(example_page):
    example_page.open()
    assert_visible(example_page.heading, description="页面主标题")
```

测试数据放在 `testdata`，可用标准库读取后交给 `pytest.mark.parametrize`。TC001 的 SauceDemo 公开演示账号保存在 `testdata/login/tc001_account.json`；Cart001 的账号和待校验的商品名称、描述、价格、数量保存在 `testdata/cart/cart001.json`；Order001、Order002 的账号、商品和结算信息分别保存在 `testdata/order/order001.json`、`testdata/order/order002.json`。真实系统的密码等敏感数据不要硬编码或用明文文件保存，应从受控环境注入。需要真实登录态的用例可加 `@pytest.mark.auth`，便于按 `-m auth` 筛选。

公共断言提供 `assert_visible`、`assert_hidden`、`assert_text`、`assert_contains_text`、`assert_count`、`assert_enabled`、`assert_checked`、`assert_value`、`assert_url`，内部均为自动重试。非 UI 的纯值校验可以直接使用普通 `assert`。

## 常见问题

- **浏览器启动失败**：执行 `python -m playwright install chromium`；有头模式需要可用的桌面会话。
- **提示未配置 UI_BASE_URL**：设置环境变量或在 `run.py` 中传 `--base-url`；也可以由页面动作直接导航到完整 http(s) 地址。
- **`run.py` 返回“没有收集到测试用例”**：确认 `testcases` 下有 `test_*.py`，且 `-k`/`-m` 筛选条件没有排除全部用例；当前应能收集到 TC001、Cart001、Order001、Order002。
- **Allure 页面一直显示 `Loading...`**：不要用 `file://` 直接打开 `index.html`。按“运行”章节执行 `allure open reports/allure-report`，或使用 `python run.py ... --serve` 自动通过本地 HTTP 打开。
- **报告未生成**：确认 `allure --version` 可用；没有 CLI 时按终端提示手动执行 `allure generate`。
- **需要更快或更慢地观察**：默认有头即可观察；`UI_SLOW_MO` 可放慢每个操作，`UI_TIMEOUT_MS` 控制等待上限。
