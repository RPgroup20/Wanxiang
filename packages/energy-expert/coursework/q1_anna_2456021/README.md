# 第一题：工作流复现（安娜，2456021）

小组 GitHub 账号：**RPgroup20**  
小组 Fork：<https://github.com/RPgroup20/Wanxiang>  
成员 GitHub：<https://github.com/tanaerdene13-png>  
负责范围：第一题 SeasonalNaive / AutoRidge 的路线 B 滚动评测复现。

## 主要结果

实际运行日期：2026-12-21。上游固定提交：`065315cc5542dcdc6963332a47c5f21e691dbae8`。

| 方法 | 验证排名 | 验证 MAE | 验证 RMSE | 测试 MAE | 测试 RMSE |
|---|---:|---:|---:|---:|---:|
| AutoRidge | 1 | 0.499290 | 0.961381 | 0.350358 | 0.697265 |
| SeasonalNaive | 2 | 0.508167 | 1.031854 | 0.372719 | 0.775818 |

按验证 MAE 选择 AutoRidge。测试 MAE 相对 SeasonalNaive 降低约 **6.00%**。
验证、测试各32个完整窗口，每窗96点，共3,072点。MAE / RMSE沿用原 CSV 的功率尺度，原说明未给可靠的单位、时区或容量，因此不擅自使用 MW 或容量归一化 nMAE。

**这两个适配器实际上只使用历史功率 y。** 文件中的 `lmd_*`、`nwp_*` 没有进入这两种模型的回归特征，不能把改善归因于气象预报。

## 阅读材料

- [完整第一题报告（PDF）](report.pdf)
- [可复制的报告正文](report.txt)
- [简短口播稿](speech.txt)
- [实测与两模型预测对比图](power_comparison.png)
- [验证排名](validation_ranking.csv)、[测试指标](test_comparison_scores.csv)
- [选定窗口逐点预测](selected_window_predictions.csv)、[全部测试逐点预测](test_comparison_forecasts.csv)
- [配置与选型记录](selection.json)、[数据审计](data_audit.json)、[核对记录](verification.json)
- [原始运行日志](console.log)、[运行环境](environment.json)、[训练内候选](tuning_trials.csv)
- [独立可运行交付包](q1_anna_2456021_bundle.zip)：包含报告、代码、数据、图表及完整证据。

报告PDF是12月21日的独立部分，封面提示组长补小组信息；合并总报告时使用本页顶部已确认的 **RPgroup20** 和 Fork 地址。

## 在本仓库重跑

建议 CPython 3.12（实际3.12.12）和独立虚拟环境。只需CPU，无需LLM API。

在仓库根目录执行：

```bash
python -m pip install -r packages/energy-expert/coursework/q1_anna_2456021/requirements.txt
python packages/energy-expert/coursework/q1_anna_2456021/run_q1.py
```

新结果写入本目录的 `rerun_results/`，不覆盖已提交的原始证据。入口调用本仓库未经修改的 `examples/pvod_models_pipeline.py`，参数为：

```text
--models SeasonalNaive AutoRidge --h 96 --step 96 --context 672
--season-length 96 --num-samples 3 --top-k 2
--plot --plot-windows 1 --plot-seed 42
```

仅核对已保存的源码和预测证据（无需安装第三方库）：

```bash
python packages/energy-expert/coursework/q1_anna_2456021/run_q1.py --verify-saved
```

也可下载独立ZIP，按其中README运行 `run_reproduction.py`。依赖是与上游锁文件对应的最小CPU集合，并非全量可选后端安装。Python / NumPy与图示抽样种子为42，上游原生Optuna种子为0，计算线程数为1。

## 评测协议与分工

遵照原版 `load_station()` 去重并从最后缺口之后截取15,802点，不插值；按时间顺序60%/20%/20%划分。训练内部91个滚动窗用于3组候选调参，验证集只做模型排名，测试集只作最终评价。测试开始前可按既定超参数在训练及验证历史上拟合一次，测试阶段权重固定。

安娜：数据审计、环境与执行入口组织、原始工作流复现、指标复核、图表及第一题报告。模型和主工作流来自上游项目，未将其声称为自行设计。这里不包含第二题研究或第三题盲测算法。上游核心代码未被修改。

上传公开版本时仅将日志中的本机绝对路径替换为`[LOCAL]`，数值结果保持原样。参考资料见报告末页及仓库原始说明。
