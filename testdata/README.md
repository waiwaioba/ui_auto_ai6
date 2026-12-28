# 测试数据约定

- 按业务模块或数据用途命名，例如 `<module>/<scenario>.json`、`<module>/<scenario>.csv`。本框架不限定数据格式，可用 Python 标准库读取后交给 `pytest.mark.parametrize`。
- `login/tc001_account.json` 保存 TC001 使用的 SauceDemo 公开演示账号；它不是生产凭据。
- `cart/cart001.json` 保存 Cart001 的公开演示账号，以及从商品页加入购物车的商品名称、描述、价格和数量，用于核对购物车中的商品信息。
- `order/order001.json` 保存 Order001 的公开演示账号、商品名称及测试用结算信息（`Test User`、`12345`）；结算信息不是真实个人数据。
- `order/order002.json` 保存 Order002 的公开演示账号、商品名称及测试用结算信息，用于验证在订单确认页取消后订单未提交成功；结算信息不是真实个人数据。
- 不要在数据文件中保存真实密码、令牌、Cookie 等敏感信息；这类值从受控环境注入。
- `auth/storage_state.json` 是默认登录态文件，目录仅保留 `.gitkeep`，真实登录态文件被 `.gitignore` 排除。
- 保存登录态使用 `fixtures.auth.save_storage_state(page)`；它是运行时生成的状态，不是测试账号数据。
