# 页面对象约定

- 当前实现可参考 `login_page.py`、`inventory_page.py` 以及购物车、结算信息和订单确认页面对象。
- 每个业务页面对应一个模块和一个 `BasePage` 子类，类名使用 `XxxPage`。
- 定位器只在本目录的具体页面类中声明，优先使用角色、标签、文本等稳定语义定位；避免把 CSS/XPath 写进测试或 Fixture。
- 页面动作通过 `self.actions` 或 `self.page` 完成，并组合成与业务含义一致的方法，例如打开页面、填写并提交一类动作；不要使用固定 `sleep`。
- 断言不写在页面动作内部。页面可以提供语义明确的定位目标或值，由测试调用 `common.assertions` 或普通 `assert`。
- 页面类必须允许 `page` 和关键字参数 `base_url`，并把 `base_url` 传给 `BasePage`；Fixture 负责实例化，测试不直接构造页面对象。
- 页面对象不负责启动、关闭浏览器或创建 Context。
