# AutoTech Frontier Daily

每日生成汽车技术前沿论文/文章简报（默认 10 篇），覆盖电池、电机、自动驾驶、座舱、芯片、底盘运动与 AI+汽车应用。

## 运行

1. `python -m venv .venv`
2. `.venv\Scripts\activate`
3. `pip install -r requirements.txt`
4. `uvicorn app.main:app --reload`

## 测试

`pytest -q`
