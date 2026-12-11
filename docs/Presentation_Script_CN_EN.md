# 3 分钟演示讲稿

对应 `Fuzzy_Greenhouse_Project_Report.pptx`，共 16 页。

**Part 1 为完整英文讲稿（正式演讲使用），Part 2 为完整中文讲稿。**两部分按页平行，页码标记用于提示翻页。

英文 193 词。按非母语 90 词/分计，纯讲述约 128 秒；每页另留 2.5 秒翻页，合计 2:48，距 3 分钟尚有约 11 秒缓冲。

## 节奏卡

| 时间 | 页 | 内容 | 词数 |
|---|---|---|---|
| 0:00–0:09 | P01 | 封面 | 11 |
| 0:09–0:14 | P02 | 路线图 | 4 |
| 0:14–0:36 | P03 | Why now — 设施迁往更难的地方 | 28 |
| 0:36–0:49 | P04 | 控制缺口 — 继电器恒温器 | 16 |
| 0:49–1:03 | P05 | 文献综述 — 四类控制器 | 17 |
| 1:03–1:13 | P06 | 方案 — 用规则替代模型 | 11 |
| 1:13–1:22 | P07 | 系统设计 — 一条闭环 | 10 |
| 1:22–1:31 | P08 | 理论(1) — 隶属函数 | 10 |
| 1:31–1:39 | P09 | 理论(2) — 规则与推理 | 8 |
| 1:39–1:47 | P10 | 实现 — 硬件与验证 | 9 |
| 1:47–2:02 | P11 | 结果(1) — 温度跟踪 | 18 |
| 2:02–2:11 | P12 | 结果(2) — 精度、能耗、磨损 | 10 |
| 2:11–2:21 | P13 | 核心影响 | 11 |
| 2:21–2:34 | P14 | 结论 | 16 |
| 2:34–2:37 | P15 | 参考文献 | 1 |
| 2:37–2:48 | P16 | 演示链接 | 13 |

---

# Part 1 · English Script

**P01**  Good morning. This project applies fuzzy logic to greenhouse climate control.  
*(0:00)*

**P02**  Six sections, three minutes.  
*(0:09)*

**P03**  First, the demand. Facilities are moving to cold, volatile regions such as Inner Mongolia and Patagonia, where coupling and the missing model persist; a small greenhouse reproduces both.  
*(0:14)*

**P04**  They still use relay thermostats: two to three kelvin overshoot, constant switching, no model to tune.  
*(0:36)*

**P05**  Why not PID? Because it needs a model for every greenhouse, whereas fuzzy logic needs twenty-five rules.  
*(0:49)*

**P06**  Hence the design: two coupled loops, validated on a digital twin.  
*(1:03)*

**P07**  Here is the wiring: an ESP32, thirty-second loop, hardware interlock.  
*(1:13)*

**P08**  Inside the controller, each variable has five triangular membership functions.  
*(1:22)*

**P09**  These feed the rules: fuzzification, firing, aggregation, defuzzification.  
*(1:31)*

**P10**  At what cost? Eighty dollars, tested over seventy-two hours.  
*(1:39)*

**P11**  Now, results. The relay controller oscillates, the PID rings, and the fuzzy controller holds through the cold front.  
*(1:47)*

**P12**  The numbers: RMSE 0.41 against 0.61, energy halved, travel down eighty-two percent.  
*(2:02)*

**P13**  In operational terms: half the energy, three times the actuator life.  
*(2:11)*

**P14**  To conclude: it matches a tuned PID with less energy and wear, though only in simulation.  
*(2:21)*

**P15**  References.  
*(2:34)*

**P16**  Finally, the links: video and code are on the final page. Thank you.  
*(2:37)*

---

# Part 2 · 中文讲稿

**P01**  本次汇报将模糊逻辑应用于温室气候控制。  
*(0:00)*

**P02**  汇报共分六个部分，时长三分钟。  
*(0:09)*

**P03**  首先看需求。气候控制设施正迁往内蒙古、巴塔哥尼亚等寒冷且多变的地区，而这些地点同样存在耦合与模型缺失问题；小型温室可以低成本地复现这两种条件。  
*(0:14)*

**P04**  这些地点目前仍在使用继电器恒温器：两到三开的超调、频繁启停，且没有可供整定的模型。  
*(0:36)*

**P05**  为什么不直接用 PID？因为它需要为每栋温室建立模型，而模糊逻辑只需要二十五条规则。  
*(0:49)*

**P06**  由此得到方案：两个耦合回路，在数字孪生上完成验证。  
*(1:03)*

**P07**  连接方式如下：一块 ESP32、三十秒的控制周期、一个硬件互锁。  
*(1:13)*

**P08**  在控制器内部，每个变量由五个三角隶属函数描述。  
*(1:22)*

**P09**  这些隶属函数输入规则库，推理依次为模糊化、触发、聚合与去模糊化。  
*(1:31)*

**P10**  成本是多少？八十美元的硬件，七十二小时内完成测试。  
*(1:39)*

**P11**  接下来看结果。继电器控制器持续振荡，PID 在阶跃后出现振铃，模糊控制器在整个冷锋过程中保持设定值。  
*(1:47)*

**P12**  具体数字：温度 RMSE 为 0.41 K，继电器方案为 0.61 K；能耗减半，执行器行程下降 82%。  
*(2:02)*

**P13**  从运营角度看：能耗减半，执行器寿命延长至三倍。  
*(2:11)*

**P14**  最后总结：它达到整定 PID 的控制精度，同时能耗更低、磨损更小，尽管评估基于仿真。  
*(2:21)*

**P15**  参考文献。  
*(2:34)*

**P16**  最后是链接：演示视频与源代码见最后一页。谢谢。  
*(2:37)*

---

## 超时应急方案

若讲到 P11 时已超过 2:00，按以下顺序删减：

- **P08** 仅保留 “five triangular membership functions”，不作展开
- **P09** 仅保留 “twenty-five rules”，不逐项列举四步
- **P10** 整页跳过，直接进入结果页

上述三处可压缩约 18 秒。

## 附：可能被追问的问题

**Q: 为什么不用 PID？它精度差不多。**

A: PID 的精度确实接近，但其前提是为每栋温室整定增益，而这在中小规模种植场景中通常不具备条件。模糊控制以可读规则替代该过程，并在能耗与磨损上分别取得 5% 与 28% 的改善。

**Q: 这些数字是否来自实测？**

A: 不是。数据来自经标定的仿真模型，三种控制器共享同一条天气曲线、同一噪声序列与同一冷锋扰动，因此对比是公平的。代码与原始数据均可复现。

**Q: 规则是如何确定的？**

A: 规则来自操作经验，按对称的 5×5 结构组织，保证每条规则都能被独立解释。这是相对神经网络的主要优势。

**Q: 为什么不直接在数据中心验证？**

A: 温室是最小的可复现系统，耦合、大惯性与剧烈扰动三种失效可在 100 平方米内同时出现，验证成本最低。规则库可平移至机房或冷库，仅需重设论域与三处增益。

**Q: 节能 49% 是如何计算的？**

A: 以四个执行器的额定功率乘以占空比，对三十秒步长积分并在七十二小时内求和，原始数据见 sim_results.json。
