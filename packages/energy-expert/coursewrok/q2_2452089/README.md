# 随机过程期末作业：第二题交付包

第二题沿用第一题的 PVOD 滚动评测，在 SeasonalNaive 和 AutoRidge 的基础上增加辐照度预报回归（NWP_OLS），比较不同辐照度变化幅度下的预测误差。

## 交给组员的材料

- [第二题_预测方法比较与误差分析报告.pdf](第二题_预测方法比较与误差分析报告.pdf) 为第二题独立报告，含评测方法、分场景结果、典型误差分析和阈值敏感性实验。
- [第二题_报告正文.txt](第二题_报告正文.txt) 便于复制到总报告。正文保留表格数据和图注，插图使用下列原图。
- [汇报口播稿.txt](汇报口播稿.txt) 约 1 分钟，配合分场景结果表和图 1。
- [图 1　功率与辐照度对比](results/case.png) 展示 2019 年 6 月 6 日至 7 日的一个测试窗口。虚线标出 6 月 7 日 04:15。
- [图 2　测试集阈值敏感性分析](results/sensitivity/test.png) 比较 3 个阈值下的 MAE 和 RMSE。[验证集对照图](results/sensitivity/validation.png) 可供补充说明。
- [主实验结果](results/scores.csv) 和 [敏感性实验结果](results/sensitivity/scores.csv) 分别给出原分组下的误差和调整阈值后的排名。

## 一键重跑

本次使用 Windows、CPython 3.12.9、NumPy 2.5.4、Matplotlib 3.11.2。主实验只用 Python 标准库。绘图及敏感性实验使用下列依赖，无需 GPU、外部 API 或密钥。

在包含 `run_q2.py` 的第二题目录下，按顺序执行以下命令。

```bash
python -m pip install numpy==2.5.4 matplotlib==3.11.2
python run_q2.py
python plot_case.py
python threshold_sensitivity.py
```

1. `run_q2.py` 从 `input/` 读取原始数据和第一题结果，核对两个基准，拟合 NWP_OLS，生成分场景结果、逐点预测、逐窗误差和典型窗口数据。
2. `plot_case.py` 读取 `results/case.csv`，生成图 1。
3. `threshold_sensitivity.py` 读取原始数据、逐点预测和主实验结果，生成 `results/sensitivity/` 下的指标表及两张对照图。

程序按脚本所在位置读写文件，重跑会更新同名结果。第二题不随机抽样，典型窗口按 3 种方法的窗口 MAE 平均值选取，无需另设随机种子。运行时保留 Python 默认的断言检查。绘制中文图表时可使用微软雅黑、黑体或 Noto Sans CJK SC 等中文字体。

## 数据来源与第一题的衔接

原始数据来自 [Wanxiang 路线 B 的 PVOD 示例](https://github.com/SLAI-wanxiang-automl/Wanxiang/tree/065315cc5542dcdc6963332a47c5f21e691dbae8/packages/energy-expert)。`input/` 已包含本部分所需的 6 个文件。

| 输入文件 | 用途 |
|---|---|
| `station00.csv` | 读取功率、辐照度预报和实测辐照度，按第一题规则去重并保留最后缺口后的连续区间 |
| `validation_SeasonalNaive.csv`、`validation_AutoRidge.csv` | 第一题两种方法的验证集逐点预测 |
| `test_comparison_forecasts.csv` | 第一题测试集逐点预测，只取 SeasonalNaive 和 AutoRidge |
| `validation_scores.csv`、`test_comparison_scores.csv` | 核对两种方法的整体 MAE 和 RMSE |

本部分直接使用第一题已保存的两种方法的预测结果，不重新训练 AutoRidge。如需从头复现这两个基准，先按第一题交付包的 README 运行 `run_reproduction.py`，再将同一次运行生成的上述 5 个结果 CSV 与对应的 `station00.csv` 放入 `input/`。

## 评测设置与结果核对

按时间顺序划分 60% 训练集、20% 验证集和 20% 测试集。预测长度和滚动步长均为 96 点，验证和测试各有 32 个完整窗口、3,072 个评分点。各阶段内回归系数固定。程序逐点核对预测起点、时间戳、预测步数和真值，并检查 SeasonalNaive 是否等于前一天对应时刻的功率。

- `results/scores.csv` 中，`split` 区分验证集和测试集，`scene` 的 `all`、`low`、`high` 分别表示全部、小变化组和大变化组。测试集整体 MAE 应为 SeasonalNaive 0.372719、AutoRidge 0.350358、NWP_OLS 0.281754。
- `results/validation_points.csv`、`results/test_points.csv` 保存两阶段的逐点真值、预测和气象数据。`results/window_mae.csv` 每行对应一个预测窗口。
- `results/case.csv` 保留图 1 的 96 个点。图中 NWP regression 对应表中的 NWP_OLS。
- `results/sensitivity/scores.csv` 按训练期第 40、50、60 百分位重新分组。P50 的窗口数、MAE 和 RMSE 应与主实验一致。P50 和 P60 之间没有验证或测试窗口换组。

数据说明未明确 station00 的功率单位、时区和容量，各项误差沿用原 CSV 数值尺度。预报发布时间无法从该文件独立核实，本次按示例假定预报在起点可用。预测窗口内的实测辐照度只用于事后分组及误差分析。

## 本部分工作

第一题提供原始数据和两种历史功率模型的预测结果。第二题完成逐点对齐与指标复核，增加无截距辐照度预报回归，比较 2 种场景下的预测误差，分析典型窗口，并检验分组阈值对结论的影响。
