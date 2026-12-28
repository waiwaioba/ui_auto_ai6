# 用例组织约定

- 按业务模块建立子目录，例如 `testcases/login/test_login.py`；有重名模块时保留 `__init__.py` 避免测试模块名冲突。
- 文件名使用 `test_*.py`，测试函数使用 `test_*`。
- 用例只依赖页面 Fixture、登录态 Fixture、测试数据和公共断言，不直接写选择器或浏览器启动代码。
- 需要真实登录态时使用 `authenticated_page` 构造的页面 Fixture，并添加 `@pytest.mark.auth`。
- Allure 分类使用 `@allure.feature`、`@allure.story`、`@allure.title` 等装饰器；方法级别的 `allure.step` 可选。
- 当前已包含 `login/test_user_login.py` 中的 TC001 用户登录用例、`cart/test_shopping_cart.py` 中的 Cart001 购物车用例，以及 `order/test_product_order.py` 中的 Order001 商品下单、Order002 商品下单异常用例；其他业务模块在需求明确后再添加。
