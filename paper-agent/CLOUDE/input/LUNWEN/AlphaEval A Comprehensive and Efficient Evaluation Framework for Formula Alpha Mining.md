# AlphaEval: A Comprehensive and Efficient Evaluation Framework for Formula Alpha Mining

Hongjun Ding $^{1,3,*}$ , Binqi Chen $^{2,4,*}$ , Jinsheng Huang $^{2,4}$ , Taian Guo $^{2,4}$ , Zhengyang Mao $^{2,4}$ , Guoyi Shao $^{1}$ , Lutong Zou $^{1}$ , Luchen Liu $^{4}$ , Ming Zhang $^{2,\text{四}}$

$^{1}$ School of EECS, Peking University, China

$^{2}$ National Key Laboratory for Multimedia Information Processing, School of Computer Science, PKU-Anker LLM Lab, Peking University, China

$^{3}$ Baruch College, City University of New York

$^{4}$ Zhengren Quant, Beijing, China

{dinghongjun, cbq, hjs, taianguo, zhengyang.mao, 2100012950, 2100012951}  $@$  stu.pku.edu.cn

liulc@zhengrenquant.com, mzhang_CS@pku.edu.cn

# Abstract

Formula alpha mining, which generates predictive signals from financial data, is critical for quantitative investment. Although various algorithmic approaches—such as genetic programming, reinforcement learning, and large language models—have significantly expanded the capacity for alpha discovery, systematic evaluation remains a key challenge. Existing evaluation metrics predominantly include backtesting and correlation-based measures. Backtesting is computationally intensive, inherently sequential, and sensitive to specific strategy parameters. Correlation-based metrics, though efficient, assess only predictive ability and overlook other crucial properties such as temporal stability, robustness, diversity, and interpretability. Additionally, the closed-source nature of most existing alpha mining models hinders reproducibility and slows progress in this field. To address these issues, we propose AlphaEval, a unified, parallelizable, and backtest-free evaluation framework for automated alpha mining models. AlphaEval assesses the overall quality of generated alphas along five complementary dimensions: predictive power, stability, robustness to market perturbations, financial logic, and diversity. Extensive experiments across representative alpha mining algorithms demonstrate that AlphaEval achieves evaluation consistency comparable to comprehensive backtesting, while providing more comprehensive insights and higher efficiency. Furthermore, AlphaEval effectively identifies superior alphas compared to traditional single-metric screening approaches. All implementations and evaluation tools are open-sourced to promote reproducibility and community engagement.

Code — https://github.com/BerkinChen/AlphaEval

# 1 Introduction

The automated mining of formula alpha is a central challenge in quantitative investment. Formula  $\mathrm{alpha}^1$ , defined as computable expressions that transform raw financial data

into signals predictive of future returns, have evolved from handcrafted models grounded in financial theory (Fama and French 2015) to large-scale automated discovery. Recent developments include genetic programming (Chen, Chen, and Du 2021; Zhang et al. 2020; Cui et al. 2021), reinforcement learning (Yu et al. 2023; Xu et al. 2024; Zhao et al. 2024; Ren et al. 2024; Zhu and Zhu 2025), generative adversarial networks (Shi et al. 2025), and large language models (LLMs) (Li et al. 2024; Tang et al. 2025), enabling the generation of vast numbers of candidate alphas.

A summary of representative alpha mining models is shown in Table 1. While many of these methods demonstrate promising results in alpha generation, their evaluation schemes are often limited, inconsistent, and incomplete. In practice, two types of evaluation are commonly used: backtesting and correlation-based metrics such as the Information Coefficient (IC) or RankIC (Wang et al. 2025). Backtesting simulates portfolio performance using historical market data, but it is inherently sequential, computationally expensive, and highly sensitive to strategy design choices. IC-based metrics provide a lightweight proxy for assessing the linear correlation between alphas and future returns, yet they focus solely on predictive ability and fail to capture other essential dimensions of alpha quality—such as temporal stability, robustness to market perturbations, diversity, and logical interpretability. These limitations make it difficult to perform fair and comprehensive comparisons across mining models, especially in contexts where backtesting strategy is different. Furthermore, most alpha mining models remain closed-source, which hinders reproducibility and slows progress in this important area of quantitative research.

To address this gap, we propose AlphaEval, a structured and efficient evaluation framework for automated alpha mining models. Unlike traditional approaches, AlphaEval evaluates an alpha mining model holistically based on the collection of alphas it produces—without requiring portfolio backtesting. Our framework scores models along five complementary dimensions: predictive power, temporal stability, robustness to market perturbations, financial logic, and

<table><tr><td>Method</td><td>Metrics</td><td>Code</td></tr><tr><td>GP</td><td>AR</td><td>X</td></tr><tr><td>AutoAlpha</td><td>IC, AR, SR</td><td>X</td></tr><tr><td>AlphaEvolve</td><td>IC, SR</td><td>X</td></tr><tr><td>AlphaGen</td><td>IC, RankIC, AR</td><td>✓</td></tr><tr><td>RiskMiner</td><td>IC, ICIR, RankIC</td><td>X</td></tr><tr><td>QFR</td><td>IC, RankIC</td><td>X</td></tr><tr><td>Alpha2</td><td>IC</td><td>X</td></tr><tr><td>AlphaForge</td><td>IC</td><td>✓</td></tr><tr><td>AlphaQCM</td><td>IC</td><td>✓</td></tr><tr><td>FAMA</td><td>RankIC, RankICIR</td><td>X</td></tr><tr><td>AlphaAgent</td><td>IC, ICIR, AR, IR, MaxDD</td><td>X</td></tr></table>

Table 1: Summary of current alpha mining models. Metrics in bold are based on backtesting.

diversity. These metrics are designed to be parallelizable, interpretable, and applicable across different models and markets.

We apply AlphaEval to a suite of representative alpha mining models. The results show that AlphaEval scores are highly consistent with precision backtesting outcomes while offering broader diagnostic insight and significantly faster evaluation. Furthermore, AlphaEval demonstrates superior alpha selection performance compared to conventional single-metric filtering approaches (e.g., by IC alone). In summary, our contributions are as follows:

- We propose AlphaEval, the first unified, backtest-free, and parallelizable framework for evaluating automated alpha mining models.  
- We design five complementary metrics that comprehensively assess the predictive quality, temporal stability, robustness, interpretability, and diversity of generated alphas.  
- We conduct large-scale benchmarking across eight popular mining models, showing AlphaEval's effectiveness and consistency with traditional backtesting.  
- We open-source all implementations and evaluation tools to foster transparency and reproducibility in the quantitative finance community.

# 2 Related Work

# Alpha Mining

Alpha mining typically consists of two sequential stages: first, generating candidate alpha set, and second, selecting and combining these alphas into a predictive signal.

In the alpha generation stage, early research primarily focused on manually crafting alphas based on economic insights or empirical patterns, exemplified by classical models such as Fama-French (Fama and French 2015) and curated alpha libraries like Alpha101 (Kakushadze 2016) and Alpha158 (Yang et al. 2020). Although these handcrafted alphas are intuitive and interpretable, their diversity and expressiveness are inherently limited. To address these limitations, researchers introduced automated approaches such as

genetic algorithm (GA) (Chen, Chen, and Du 2021; Zhang et al. 2020; Cui et al. 2021), reinforcement learning (RL) (Yu et al. 2023; Zhu and Zhu 2025), generative adversarial networks (GANs) (Shi et al. 2025) and more recently, large language models (LLMs) (Li et al. 2024; Tang et al. 2025). Evolutionary algorithms and RL-based methods systematically explore large symbolic search spaces, generating a substantial number of potential alphas; however, these automated methods frequently produce factors lacking clear financial interpretability and often face challenges in generalizing across different market conditions. LLM-based approaches leverage financial linguistic understanding to generate more interpretable and semantically meaningful alpha expressions, but often lack comprehensive validation of their practicality due to simplified evaluation criteria.

In the alpha selection and combination stage, generated alpha candidates are assessed and integrated into predictive strategies. A common workflow involves applying metric-based thresholding, such as Information Coefficient (IC) or Sharpe ratio, to initially filter promising alphas, followed by modeling their relationships through techniques including linear regression, LightGBM (Ke et al. 2017), or XGBoost (Chen and Guestrin 2016). An alternative strategy employed by RL-based methods (e.g., AlphaGen, AlphaQCM) directly incorporates the selection and combination tasks into the alpha discovery process itself. These methods optimize portfolio-level performance metrics as rewards during alpha search, thereby creating an end-to-end optimization framework. Although this integrated optimization strategy shows promise in enhancing alpha quality, it increases model complexity and computational cost, requiring stronger supervision signals and longer training cycles.

# Alpha Evaluation Metrics

The dominant evaluation metrics in alpha mining focus on assessing predictive power. Information Coefficient (IC), RankIC, and various return-based metrics (e.g., annual return, Sharpe ratio) are widely used to quantify the association between alpha signals and future returns. While effective in measuring short-term predictability, these metrics offer a narrow view of alpha quality. They fail to account for critical properties such as stability over time, robustness to market noise, structural diversity among alphas, and logical consistency. Moreover, backtesting—a common but expensive evaluation method—introduces sensitivity to strategy configurations, suffers from low parallelism, and limits its scalability in large-scale alpha generation tasks.

In addition, current evaluation protocols typically treat each alpha independently, lacking a mechanism to assess the collective performance or quality of the alpha set generated by a mining model. This hinders fair comparison between models and undermines efforts to understand their generalization capabilities. A more holistic evaluation framework is urgently needed to support model-level diagnosis and efficient alpha selection.

# Interpretability and Robustness in Quantitative Models

In practical financial applications, interpretability and robustness are increasingly viewed as essential for risk management, regulatory compliance, and human-in-the-loop decision making (Rudin 2019; Tatsat and Shater 2025). Formulaic alphas—unlike deep learning-based signals—have the advantage of being inherently transparent and interpretable. Yet, few existing benchmarks incorporate metrics that explicitly reward logical clarity or penalize unstable behavior.

Recent work in interpretable machine learning has emphasized model transparency (Rane, Choudhary, and Rane 2023; Ravi et al. 2025) and behavioral consistency (Chen 2023; Sepulveda et al. 2025), but their application in alpha mining remains limited. Likewise, robustness to noise and temporal perturbations is rarely examined in evaluating alpha quality, despite being critical for real-world deployment.

Our work fills these gaps by proposing AlphaEval, a unified evaluation framework that integrates interpretability, stability, and robustness into the assessment of alpha mining algorithms. In doing so, we shift the focus from narrow, label-dependent metrics to a more comprehensive, model-level evaluation approach.

# 3 Definition & Preliminary

Let  $X \in \mathbb{R}^{T \times N \times F}$  denote a panel of financial features, where  $T$  is the number of time steps,  $N$  is the number of assets (e.g., stocks), and  $F$  is the number of features per asset. Correspondingly, let  $y \in \mathbb{R}^{T \times N}$  denote the future returns:

$$
y _ {t, n} ^ {\Delta T} = \frac {\operatorname {c l o s e} _ {t + \Delta T , n} - \operatorname {c l o s e} _ {t , n}}{\operatorname {c l o s e} _ {t , n}}, \tag {1}
$$

where  $\mathrm{close}_{t,n}$  denotes the closing price of stock  $n$  at time  $t$ ,  $\Delta T$  denotes the prediction interval<sup>2</sup>.

The goal of alpha mining is to construct a set of alphas  $\mathcal{A} = \{\alpha_i\}_{i=1}^K$ , where each  $\alpha_i$  is a symbolic or parametric function that produces a score matrix  $S^{(i)} \in \mathbb{R}^{T \times N}$ :

$$
S _ {t, n} ^ {(i)} = \alpha_ {i} \left(X _ {t - L ^ {(i)} + 1: t, n,:}\right), \tag {2}
$$

where  $X_{t - L^{(i)} + 1:t,n,:}\in \mathbb{R}^{L^{(i)}\times F}$  denotes the sequence of past  $L^{(i)}$  feature vectors of asset  $n$  up to time  $t$ . Each alpha thus operates on a temporal slice of the data and outputs a scalar score per asset and time.

Stage I: Alpha Generation. The first stage aims to discover candidate alphas from the data via automated procedures. These include symbolic regression (e.g., genetic programming), reinforcement learning, or language models. The outcome is a candidate pool:

$$
\mathcal {A} _ {\text {g e n}} = \left\{\alpha_ {1}, \alpha_ {2}, \dots , \alpha_ {K} \right\}, \quad \alpha_ {i}: \mathbb {R} ^ {F} \rightarrow \mathbb {R}. \tag {3}
$$

Each  $\alpha_{i}$  maps asset-level features to scalar scores over the entire panel  $X$ , resulting in a matrix  $S^{(i)}\in \mathbb{R}^{T\times N}$ .

Stage II: Alpha Selection and Combination. Given the candidate pool  $\mathcal{A}_{\mathrm{gen}}$ , the second stage selects a subset  $\mathcal{A}_{\mathrm{sel}} \subseteq \mathcal{A}_{\mathrm{gen}}$  and combines them into a final signal matrix  $S \in \mathbb{R}^{T \times N}$ :

$$
S _ {t, n} = \mathcal {F} \left(\left\{\alpha_ {i} \left(X _ {t - L ^ {(i)} + 1: t, n,:}\right) \right\} _ {\alpha_ {i} \in \mathcal {A} _ {\mathrm {s e l}}}\right), \tag {4}
$$

where  $\mathcal{F}$  denotes a combination function, such as a weighted linear combination or a nonlinear model like LightGBM (Ke et al. 2017) or XGBoost (Chen and Guestrin 2016).

# 4 AlphaEval

To enable efficient and comprehensive evaluation of alpha mining models, we introduce AlphaEval, a multidimensional assessment framework that quantifies the quality of both the generated alpha signals and the underlying mining algorithms.

Unlike traditional evaluation paradigms focused solely on predictive metrics such as IC or backtest returns, AlphaEval offers a unified benchmark across five complementary dimensions: predictive power, temporal stability, robustness to market perturbations, financial logic, and diversity. Among them, the first four dimensions are evaluated for the alpha quality and the last one dimension is evaluated for the mining ability of the model. An overview of AlphaEval is shown in Figure 1. In the following, we detail the motivation and implementation of each evaluation dimension.

# Predictive Power

The most fundamental property of an alpha is its ability to predict future returns. In AlphaEval, we retain this classical perspective and include predictive power as one core dimension.

We adopt two widely used correlation-based metrics:

- Information Coefficient (IC): Defined as the average Pearson correlation between the alpha scores  $S_{t,}$  and the realized returns  $y_{t,}$ ; across assets over all time steps:

$$
\mathrm {I C} = \frac {1}{T} \sum_ {t = 1} ^ {T} \mathrm {I C} _ {t}, \tag {5}
$$

$$
\mathrm {I C} _ {t} = \frac {\sum_ {i = 1} ^ {N} \left(S _ {t , i} - S _ {t , :} ^ {-}\right) \left(y _ {t , i} - y _ {t , :} ^ {-}\right)}{\sqrt {\sum_ {i = 1} ^ {N} \left(S _ {t , i} - S _ {t , :} ^ {-}\right) ^ {2}} \sqrt {\sum_ {i = 1} ^ {N} \left(y _ {t , i} - y _ {t , :} ^ {-}\right) ^ {2}}}. \tag {6}
$$

- Rank Information Coefficient (RankIC): Defined as the average Spearman rank correlation between  $S_{t,}$  and  $y_{t,}$ ; across time:

$$
\operatorname {R a n k I C} = \frac {1}{T} \operatorname {R a n k I C} _ {t}, \tag {7}
$$

$$
\operatorname {R a n k I C} _ {t} = \sum_ {t = 1} ^ {T} \left(1 - \frac {6 \sum_ {i = 1} ^ {N} d _ {i} ^ {2}}{N \left(N ^ {2} - 1\right)}\right), \tag {8}
$$

$$
d _ {i} \equiv R \left[ S _ {t, i} \right] - R \left[ y _ {t, i} \right], \tag {9}
$$

where  $R\left[\cdot_{t,i}\right]$  denotes the rank of  $\cdot_{t,i}$  in  $\cdot_{t,\cdot}$ .

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/926e7e4f-b2e3-4ba3-8562-09782b0f5ea0/be85e474bd2785f8b0e3f424bef35a0aa79680127a23df9c1eecf6f82bbf01ed.jpg)  
Figure 1: Overview of AlphaEval. After getting the alpha calculation results from the alpha mining model, the combined alphas are obtained by the alpha combination model and evaluated by AlphaEval, which can get the scores of different dimensions for a comprehensive evaluation of the model.

Based on these metrics, we propose the Predictive Power Score (PPS), defined as follows:

$$
\mathrm {P P S} = \beta \cdot \mathrm {I C} + (1 - \beta) \cdot \text {R a n k I C}, \tag {10}
$$

where  $\beta$  is a hyperparameter that controls the IC and RankIC occupancy. The metric summarize the predictive strength of an alpha across time. A higher PPS indicates stronger alignment between the alpha scores and subsequent asset returns, which is crucial for investment decision-making.

# Temporal Stability

While high predictive accuracy is desirable, unstable alphas are difficult to deploy in real trading environments. Temporal stability measures how consistent an alpha's ranking of assets remains across consecutive time steps, reflecting its reliability over time.

To quantify this, we propose the Relative Rank Entropy (RRE):

$$
\mathrm {R R E} = \frac {1}{T - 1} \sum_ {t = 2} ^ {T} \frac {1}{1 + \mathrm {K L} \left(S _ {t} \| S _ {t - 1}\right)}, \tag {11}
$$

where  $\mathrm{KL}(p\| q)$  is a divergence-based entropy between two rank vectors at time  $t$  and  $t - 1$ . In practice, we compute the KL dispersion by converting the ranked arrangement into

a discrete distribution:

$$
p \left(S _ {t, i}\right) = \frac {R \left[ S _ {t , i} \right]}{\sum_ {j = 1} ^ {N} R \left[ S _ {t , j} \right]}, \tag {12}
$$

$$
\operatorname {K L} \left(S _ {t} \| S _ {t - 1}\right) = \sum_ {i = 1} ^ {N} p \left(S _ {t, i}\right) \log \frac {p \left(S _ {t , i}\right)}{p \left(S _ {t - 1 , i}\right)}. \tag {13}
$$

A higher RRE indicates greater temporal consistency in asset ranking, which is favorable for stable portfolio construction and lower turnover. This stability is a desirable property in risk-sensitive or strategy-constrained scenarios.

# Robustness to Market Perturbations

In financial markets, features are often subject to random fluctuations or structural shocks. A robust alpha should remain stable under such perturbations. To this end, we propose Perturbation Fidelity Score (PFS) to evaluate the sensitivity of alpha rankings to input-level noise.

Formally, let  $\varepsilon \sim \mathcal{D}$  be a perturbation applied to the original feature tensor  $X$ , and define the perturbed alpha score as  $S' = \alpha(X + \varepsilon)$ . The robustness of an alpha is quantified as the correlation between the original and perturbed asset rankings:

$$
\mathrm {P F S} _ {\mathcal {D}} = \operatorname {C o r r} \left(S, S ^ {\prime}\right), \tag {14}
$$

where  $\mathrm{Corr}(\cdot ,\cdot)$  denotes the Spearman rank correlation, similar to the RankIC definition above.

We consider two types of perturbation distributions:

- Gaussian noise ( $\varepsilon \sim \mathcal{N}(0, \sigma^2)$ ): simulates random fluctuations driven by market sentiment or microstructure noise.  
-  $t$ -distribution  $(\varepsilon \sim t(\nu))$ : mimics structural market shocks such as policy changes or crises, introducing heavy-tailed disturbances.

Based on these two different perturbations, the PFS is defined as follows:

$$
\mathrm {P F S} = \min  \left\{\mathrm {P F S} _ {\mathcal {N} (0, \sigma^ {2})}, \mathrm {P F S} _ {t (\nu)} \right\}. \tag {15}
$$

An alpha with high PFS is considered more robust and reliable in volatile or nonstationary market environments.

# Financial Logic

In addition to statistical properties, the financial interpretability of alpha signals plays a crucial role in practical deployment, especially for risk management and compliance purposes. To assess the financial plausibility of a given alpha, we introduce a Logic Score, rated by a Large Language Model with financial knowledge.

Given the symbolic expression or natural language description of an alpha  $\alpha_{i}$ , we prompt an LLM to evaluate its logical coherence, economic intuition, and interpretability.

The LLM's response is parsed to extract a numerical score, which we denote as the Logic Score for  $\alpha_{i}$ . We average this score across a set of alphas to summarize the logical quality of a mining algorithm.

While inherently subjective, this mechanism reflects a growing trend of combining human-aligned reasoning with automated alpha discovery. It complements traditional metrics by incorporating domain-informed assessments that cannot be easily captured by statistical measures alone.

# Diversity

A desirable alpha set should contain diverse signals to avoid redundancy and enhance robustness when combined. We propose Diversity Entropy (DE), which quantifies the diversity of the selected alpha set by analyzing the covariance structure of the output signals.

Let  $\{S^{(i)}\}_{i = 1}^{m}$  be  $m$  selected alpha signals, each flattened into a vector over all  $(t,n)$  pairs. Let  $\bar{C}\in \mathbb{R}^{m\times m}$  be the covariance matrix computed over these  $m$  alpha vectors. We denote the eigenvalues of  $C$  as  $\lambda_1,\lambda_2,\dots ,\lambda_m$

To measure the distributional spread of variance across alpha signals, we normalize the eigenvalues into a probability distribution:

$$
p _ {i} = \frac {\lambda_ {i}}{\sum_ {j = 1} ^ {m} \lambda_ {j}}. \tag {16}
$$

The DH is then defined as the entropy of this distribution:

$$
\mathrm {D H} = \frac {- \sum_ {i = 1} ^ {m} p _ {i} \log p _ {i}}{\log m}. \tag {17}
$$

Higher entropy indicates a more diverse alpha set that captures complementary information from multiple dimensions.

# 5 Experiments & Results

In this section, we conduct comprehensive experiments to demonstrate the effectiveness and practicality of the ALPHAEVAL framework. We aim to answer the following questions:

- Q1: How do mainstream models perform under the evaluation of AlphaEval?  
- Q2: Do the proposed evaluation dimensions offer complementary information beyond traditional metrics?  
- Q3: Are the evaluation scores aligned with real-world investment behaviors such as turnover and drawdown?  
- Q4: Does AlphaEval significantly speed up the evaluation process compared to backtesting-based evaluation systems?

# Experimental Setting

All evaluations are conducted using our implementation of AlphaEval on the public Qlib platform. We use both A-share and U.S. stock datasets provided by Qlib as our evaluation benchmarks. For the Predictive Power Score (PPS), we set the weighting parameter  $\beta$  to 0.5 to balance between predictive accuracy and stability over time. For the Perturbation Fidelity Score (PFS), we apply two types of noise: Gaussian and Student's t-distributed. The standard deviation of Gaussian noise is set to the average daily volatility of the corresponding market index. For the t-distribution, the degrees of freedom are fixed at 3, and the distribution is rescaled to match the same standard deviation as the Gaussian case. This ensures a controlled comparison of robustness to market sentiment perturbations and policy changes perturbations.

# Main Results

To answer Q1, We group models by methodology—genetic algorithm (GA-Based), reinforcement learning (RL-Based), generative adversarial networks (GANs-Based), and LLMs (LLMs-Based)—and compare them across all dimensions. Table 2 presents the performance of all baseline models under the proposed AlphaEval framework.

GA-based methods demonstrate strong robustness and stability, with GP achieving the highest robustness (0.983) and AutoAlpha excelling in diversity (0.946), though overall interpretability remains limited. RL-based methods, particularly AlphaGen, show outstanding stability (0.978) and robustness (0.997), alongside competitive predictive power, but suffer from low logic scores, indicating poor transparency. GANs-based methods offer high predictive performance (0.040 for AlphaForge) and solid stability, but their robustness and logic consistency are less reliable. In contrast, LLMs-based methods—especially AlphaAgent—achieve the best overall trade-off: highest predictive power (0.041), best logic clarity (70.0), and strong diversity, but with slightly lower robustness. These results suggest that while RL and GA methods offer behavioral reliability and search diversity, LLMs stand out by combining high predictive accuracy with semantic interpretability, making them particularly well-suited for human-in-the-loop financial applications.

Table 2: Performance of alpha mining models on A-Share under the AlphaEval framework. Bold is the highest, underlined is the second, random is only used as a reference value and is not involved in the comparison.  

<table><tr><td colspan="2">Method</td><td>Predictive↑</td><td>Stability↑</td><td>Robustness↑</td><td>Diversity↑</td><td>Logic↑</td></tr><tr><td></td><td>Random</td><td>0.009</td><td>0.844</td><td>0.846</td><td>0.981</td><td>60.0</td></tr><tr><td rowspan="3">GA-Based</td><td>GP</td><td>0.017</td><td>0.724</td><td>0.983</td><td>0.693</td><td>63.5</td></tr><tr><td>AutoAlpha</td><td>0.027</td><td>0.774</td><td>0.971</td><td>0.946</td><td>64.0</td></tr><tr><td>AlphaEvlove</td><td>0.028</td><td>0.975</td><td>0.688</td><td>0.897</td><td>63.0</td></tr><tr><td rowspan="2">RL-Based</td><td>AlphaGen</td><td>0.034</td><td>0.978</td><td>0.997</td><td>0.650</td><td>59.0</td></tr><tr><td>AlphaQCM</td><td>0.029</td><td>0.975</td><td>0.996</td><td>0.477</td><td>62.0</td></tr><tr><td>GANs-Based</td><td>AlphaForge</td><td>0.040</td><td>0.977</td><td>0.677</td><td>0.743</td><td>62.5</td></tr><tr><td rowspan="2">LLMs-Based</td><td>FAMA</td><td>0.031</td><td>0.868</td><td>0.992</td><td>0.831</td><td>69.0</td></tr><tr><td>AlphaAgent</td><td>0.041</td><td>0.779</td><td>0.415</td><td>0.812</td><td>70.0</td></tr></table>

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/926e7e4f-b2e3-4ba3-8562-09782b0f5ea0/0f9852c058f20ddcb24a5c43a8e28f4b5076b95d59a61090e76c4591cc3ee2db.jpg)  
Figure 2: Cumulative returns of portfolios constructed by selecting top-ranked alpha alphas based on different evaluation metrics: PPS, RRE, PFS, LLM Logic Score, and the integrated AlphaEval score.

# Ablation Study

To answer Q2, we conduct an ablation study based on metric-specific alpha selection. From the full set of candidate alphas—generated during the model search process, including those not selected for final output—we construct portfolios using top-ranked alphas according to individual metrics: Predictive Power Score (PPS), Relative Rank Entropy (RRE), Perturbation Fidelity Score (PFS), and LLM Logic Score. These are compared against the integrated selection based on the full AlphaEval score.

Figure 2 shows the cumulative returns on the A-share market from 2021 to 2024. We find that each individual metric contributes positively to portfolio performance, reflecting its unique perspective on alpha quality. PPS and LLM Logic yield relatively strong returns, highlighting their effective

ness in capturing predictive and semantic strength, respectively. However, when used alone, they occasionally suffer from instability or diminished robustness. In contrast, RRE and PFS provide more conservative but stable profiles, emphasizing structural stability and noise resistance.

Importantly, the full AlphaEval score, which integrates all metrics, consistently outperforms any single-metric selection. This confirms that the proposed dimensions capture complementary aspects of alpha quality—such as predictability, robustness, diversity, and interpretability—and their combination leads to a more reliable and effective evaluation signal than traditional metrics alone.

# Justification of Evaluation Dimensions

To answer Q3, we analyzed and verified the rationality of the newly proposed metrics:

- Temporal Stability vs. Turnover: To assess the interpretability of Relative Rank Entropy (RRE), we examined its relationship with the annualized turnover rate (AnnTurn). As shown in Figure 3(a), RRE exhibits a strong and statistically significant negative linear correlation with turnover. The fitted regression line indicates that as RRE increases—i.e., as alpha scores become more stable and structured—the resulting strategy becomes significantly less reactive, reflected in lower turnover rates. This suggests that RRE not only serves as a theoretical measure of rank consistency, but also reflects practical trading behavior.

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/926e7e4f-b2e3-4ba3-8562-09782b0f5ea0/111cb89cd50947b8c9e770b125e07653273a8f1d678968c567bef255b737c9bb.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/926e7e4f-b2e3-4ba3-8562-09782b0f5ea0/2e87445fb274325da06b0de76c063ea5842bbf21ff6e65bd5129fa939716721c.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/926e7e4f-b2e3-4ba3-8562-09782b0f5ea0/3226868f66d79ad81a19a508766913083f673369d7d79cc2fb38108901a66dcd.jpg)  
Figure 3: (a) Relative Rank Entropy (RRE) exhibits a strong negative correlation with annualized turnover (AnnTurn), suggesting that more temporally stable signals result in lower trading activity. (b) Alphas with higher Perturbation Fidelity Score  $(\mathrm{PFS} \geq 0.9)$  show significantly lower maximum drawdown (MaxDD), indicating greater robustness to market perturbations. (c) The LLM-based logic score aligns closely with human expert rankings, as evidenced by consistently high NDCG@k values across different cutoff thresholds. (d) AlphaEval significantly reduces evaluation time compared to traditional backtesting, highlighting its efficiency and scalability.

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/926e7e4f-b2e3-4ba3-8562-09782b0f5ea0/ac7e97d15bf5d83a1f7fbcec2b2c4135401804af4840e89bed96bcc42d71af3b.jpg)

- Robustness vs. MaxDrawdown: To evaluate the practical utility of PFS, we partitioned the alpha pool based on a threshold of  $\mathrm{PFS} \geq 0.9$ . As illustrated in Figure 3(b), the high-PFS group exhibited substantially lower Max Drawdown (MaxDD), with a tighter and more favorable distribution. Statistical testing confirmed the difference to be highly significant. These results demonstrate that PFS is not only a predictive score but also an effective selection criterion for identifying robust, low-risk strategies.  
- Logic Score vs. Human Expert Judgment: We compute NDCG@k across multiple cutoff values (k ∈ 5,10,20,50,100) to assess the model's alignment with human rankings at different granularities (Järvelin and

Kekäläinen 2002; Wang et al. 2013). As shown in Figure 3(c), the model achieves consistently high NDCG scores, indicating strong agreement with human judgment in both top-ranked and overall alpha evaluation. These results further support the validity of the logic consistency dimension used in AlphaEval.

- Diversity via Covariance Entropy: The proposed Diversity Entropy (DH) provides a principled way to quantify the spread of variance across alpha signals by analyzing the spectrum of their covariance matrix. Intuitively, when multiple signals are highly correlated or collinear, their variance is concentrated along a few principal components, resulting in a low-entropy eigenvalue distribution. In contrast, when signals are orthogonal or capture complementary information, variance is more evenly distributed, yielding higher entropy. Therefore, DH serves as an effective proxy for the intrinsic dimensionality of the signal set, and can be used to detect and penalize multicollinearity.

These results demonstrate that the AlphaEval metrics are not only computationally efficient but also aligned with real-world financial behaviors and theoretical intuition.

# Evaluation Efficiency

To address this issue, we compared the evaluation efficiency of AlphaEval with that of a traditional backtesting-based system. For the parts of the computation that can be parallelized, we use 20 processes to parallelize the computation. As shown in Figure 3(d), AlphaEval achieves a significant speedup, reducing relative evaluation time by more than  $25\%$ . This improvement stems primarily from its backtesting-free design: all evaluation metrics in AlphaEval are formulated as functions that can be computed independently in parallel, in contrast to the inherently sequential nature of portfolio backtesting. This enables scalable and fast evaluations and accelerates the alpha mining process.

# 6 Conclusion

This paper introduces AlphaEval, a unified, backtesting-free, and parallelizable framework for evaluating automated alpha mining models. Motivated by the limitations of existing evaluation practices—such as over-reliance on backtesting and incomplete single-metric analysis—we propose a set of five complementary metrics that together offer a holistic view of alpha quality: predictive power, temporal stability, robustness, logical consistency, and diversity.

Extensive experiments across a diverse set of alpha mining paradigms—including genetic programming, reinforcement learning, generative models, and large language models—demonstrate the effectiveness of AlphaEval. The framework not only provides reliable scores that align well with backtesting outcomes but also offers additional interpretability and diagnostic insight. Our ablation study confirms that the evaluation dimensions are complementary, and empirical analysis shows their alignment with real-world financial behaviors such as turnover and drawdown. Moreover, AlphaEval significantly improves evaluation effi

ciency, enabling scalable alpha screening in large-scale mining pipelines.

By decoupling evaluation from backtesting and providing open-source tools, AlphaEval contributes to greater transparency, comparability, and reproducibility in alpha alpha research. We hope this work lays the foundation for more principled and interpretable development of alpha mining models in both academic and industrial settings.

One promising direction is to incorporate AlphaEval not only as a post-hoc evaluation tool but also as a feedback signal during alpha generation. For example, AlphaEval scores can be used to guide the search or training process of generative models—either by integrating them into reinforcement learning rewards, differentiable loss functions, or LLM-based prompt engineering. This would enable the development of self-improving alpha mining agents that optimize not only for predictive performance but also for stability, interpretability, and robustness. Additionally, extending AlphaEval to multi-frequency, multi-asset, and cross-market settings remains an important avenue for future research.

# A Basic Metrics

For metrics used in previous work, the exact definition is given here.

ICIR: Based on the definition of IC, ICIR can be defined as follows:

$$
\mathrm {I C I R} = \frac {\mathrm {I C}}{\sqrt {\frac {1}{T - 1} \sum_ {i = 1} ^ {T} \left(\mathrm {I C} _ {t} - \mathrm {I C}\right) ^ {2}}}, \tag {18}
$$

RankICIR is defined similarly.

AR: Given the final score matrix  $S \in \mathbb{R}^{T \times N}$ , a daily long-short portfolio is constructed at each time step  $t$ . Let  $w_{t} \in \mathbb{R}^{N}$  denote the portfolio weights:

$$
w _ {t, n} = \left\{ \begin{array}{l l} + \frac {1}{K}, & \text {i f} S _ {t, n} \text {i s i n t h e t o p - K}, \\ - \frac {1}{K}, & \text {i f} S _ {t, n} \text {i s i n t h e b o t t o m - K}, \\ 0, & \text {o t h e r w i s e}, \end{array} \right. \tag {19}
$$

where  $K$  is the number of assets selected for both long and short sides. The portfolio return at time  $t$  is defined as:

$$
r _ {t} ^ {\Delta T} = w _ {t} ^ {\top} y _ {t} ^ {\Delta T}. \tag {20}
$$

Therefore, Annualized Return (AR) can be defined as:

$$
\mathrm {A R} = \bar {r} \cdot D, \tag {21}
$$

where  $\bar{r} = \frac{1}{T}\sum_{t=1}^{T}r_t$  is the average daily return, and  $D$  denotes the number of trading days in a year (typically  $D = 252$ ).

SR: Sharpe Ratio (SR) measures the performance of an investment compared to a risk-free asset, after adjusting for its risk. The definition is follows:

$$
\mathrm {S R} = \frac {\bar {r}}{\sigma_ {r}} \cdot \sqrt {D}, \tag {22}
$$

where  $\sigma_r = \sqrt{\frac{1}{T - 1}\sum_{t = 1}^T(r_t - \bar{r})^2}$  is the standard deviation of daily returns. The risk-free rate is assumed to be zero for simplicity.

Turnover Rate: Turnover Rate measures the trading frequency implied by the signal. A higher turnover indicates more frequent portfolio rebalancing, which may lead to increased transaction costs and lower net returns in real-world deployment. It can be defined as:

$$
\operatorname {T u r n} = \frac {1}{T - 1} \sum_ {t = 2} ^ {T} \left| w _ {t} - w _ {t - 1} \right| _ {1}, \tag {23}
$$

where  $|\cdot|_1$  denotes the  $\ell_1$  norm, measuring the total absolute change in position weights across consecutive time steps. The range of the turnover rate is [0, 2].

MDD: Maximum Drawdown (MaxDD) quantifies the worst-case loss from a historical peak in the cumulative return curve. It reflects the risk of large interim losses and is widely used as a measure of downside risk in portfolio evaluation. Let the cumulative net asset value (NAV) series be defined as:

$$
\mathrm {N A V} t = \prod i = 1 ^ {t} \left(1 + r _ {i}\right). \tag {24}
$$

Then the maximum drawdown is computed as:

$$
\operatorname {M a x D D} = \max  _ {t \in [ 1, T ]} \left(\max  _ {s \in [ 1, t ]} \frac {\mathrm {N A V} _ {s} - \mathrm {N A V} _ {t}}{\mathrm {N A V} _ {s}}\right), \tag {25}
$$

representing the largest observed loss from a peak to a subsequent trough in the NAV curve.

# B Datasets

We get the A-share dataset and S&P 500 dataset from Qlib. The time ranges for Train/Valid/Test on A-Share dataset are 2010-01-01 - 2019-12-31/2020-01-01 - 2020-12-31/2021-01-01 - 2024-12-31. The time ranges for Train/Valid/Test on S&P 500 dataset are 2010-01-01 - 2015-12-31/2016-01-01 - 2016-12-31/2017-01-01 - 2020-12-31.

# C Feature & Operator

The features used in the alpha mining process and their meanings are in Table 3.

<table><tr><td>Name</td><td>Meaning</td></tr><tr><td>adjclose</td><td>Adjusted closing price</td></tr><tr><td>amount</td><td>Total trading amount</td></tr><tr><td>change</td><td>Price change compared to previous close</td></tr><tr><td>close</td><td>Closing price of the trading day</td></tr><tr><td>factor</td><td>Adjustment factor for price normalization</td></tr><tr><td>high</td><td>Highest price during the trading day</td></tr><tr><td>low</td><td>Lowest price during the trading day</td></tr><tr><td>open</td><td>Opening price of the trading day</td></tr><tr><td>volume</td><td>Number of shares traded</td></tr><tr><td>vwap</td><td>Volume-weighted average price</td></tr></table>

Table 3: Feature names and their corresponding meanings.

The operators used in the alpha mining process and their meanings are in Table 4.

<table><tr><td>Operator</td><td>Meaning</td></tr><tr><td>Abs(x)</td><td>Absolute value of x</td></tr><tr><td>Sign(x)</td><td>Sign of x: 1 if x &gt; 0, -1 if x &lt; 0, 0 if x = 0</td></tr><tr><td>Log(x)</td><td>Natural logarithm of x</td></tr><tr><td>Power(x, y)</td><td>x raised to the power of y</td></tr><tr><td>Add(x, y)</td><td>Element-wise addition of x and y</td></tr><tr><td>Sub(x, y)</td><td>Element-wise subtraction of y from x</td></tr><tr><td>Mul(x, y)</td><td>Element-wise multiplication of x and y</td></tr><tr><td>Div(x, y)</td><td>Element-wise division of x by y</td></tr><tr><td>Ref(x, d)</td><td>Value of x d days ago</td></tr><tr><td>Delta(x, d)</td><td>Today&#x27;s value of x minus the value of x d days ago</td></tr><tr><td>WMA(x, d)</td><td>Weighted moving average over the past d days with linearly decaying weights</td></tr><tr><td>EMA(x, d)</td><td>Exponential moving average over the past d days</td></tr><tr><td>Min(x, d)</td><td>Time-series minimum of x over the past d days</td></tr><tr><td>Max(x, d)</td><td>Time-series maximum of x over the past d days</td></tr><tr><td>IdxMax(x, d)</td><td>Index of the day when Max(x, d) occurs (0 = today)</td></tr><tr><td>IdxMin(x, d)</td><td>Index of the day when Min(x, d) occurs (0 = today)</td></tr><tr><td>Rank(x, d)</td><td>Rank of today&#x27;s x among the past d days (1 = lowest, d = highest)</td></tr><tr><td>Sum(x, d)</td><td>Time-series sum of x over the past d days</td></tr><tr><td>Mean(x, d)</td><td>Time-series mean of x over the past d days</td></tr><tr><td>Std(x, d)</td><td>Moving standard deviation of x over the past d days</td></tr><tr><td>Var(x, d)</td><td>Moving variance of x over the past d days</td></tr><tr><td>Skew(x, d)</td><td>Time-series skewness of x over the past d days</td></tr><tr><td>Kurt(x, d)</td><td>Time-series kurtosis of x over the past d days</td></tr><tr><td>Med(x, d)</td><td>Median of x over the past d days</td></tr><tr><td>Mad(x, d)</td><td>Median absolute deviation of x over the past d days</td></tr><tr><td>Slope(x, d)</td><td>Slope of linear regression fit to x over the past d days</td></tr><tr><td>Rsquare(x, d)</td><td>R-squared of linear regression fit to x over the past d days</td></tr><tr><td>Resi(x, d)</td><td>Residual of linear regression fit to x over the past d days</td></tr><tr><td>Greater(x, y)</td><td>1 if x &gt; y, else 0</td></tr><tr><td>Less(x, y)</td><td>1 if x &lt; y, else 0</td></tr><tr><td>Corr(x, y, d)</td><td>Time-series Pearson correlation between x and y over the past d days</td></tr><tr><td>Cov(x, y, d)</td><td>Time-series covariance between x and y over the past d days</td></tr></table>

Table 4: Operators and their corresponding meanings.

# D Significance Analysis

In this section, we analyze the significance of the linear fitting experiments of RRE to the annualized turnover rate in the main text, as well as the experiments comparing the threshold of PFS to MaxDD.

Table 5 shows the results of an OLS regression predicting annualized turnover using RRE as the sole independent variable. The coefficient for RRE is significantly negative ( $\beta = -4.361$ ,  $p < 0.001$ ), indicating that higher RRE scores are strongly associated with lower turnover rates. The model explains  $81.5\%$  of the variance in turnover ( $R^2 = 0.815$ ), suggesting that RRE can serve as a meaningful proxy for trading intensity.

To assess the effectiveness of PFS as a filtering criterion for strategy robustness, we compared Max Drawdown (MaxDD) between groups with PFS  $\geq 0.9$  and PFS  $< 0.9$ . As reported in Table 6, the difference in MaxDD between the two groups was statistically significant. The independent samples t-test yielded  $t(70.59) = 4.12$ ,  $p = 0.0001$ , while the non-parametric Mann-Whitney U test also confirmed this difference ( $U = 11,381.5$ ,  $p = 0.0001$ ). These results indicate

Table 5: OLS Regression Results: RRE as Predictor of Annualized Turnover  

<table><tr><td>Variable</td><td>Coefficient</td><td>Std. Error</td></tr><tr><td>Intercept</td><td>4.494***</td><td>0.104</td></tr><tr><td>RRE</td><td>-4.361***</td><td>0.113</td></tr><tr><td colspan="3">Model Statistics</td></tr><tr><td>R2</td><td>0.815</td><td></td></tr></table>

\*\*\* p<0.001

Table 6: Statistical Comparison of MaxDD between High and Low PFS Groups (Threshold = 0.9)  

<table><tr><td>Test</td><td>Statistic</td><td>p-value</td></tr><tr><td>T-test</td><td>t = 4.122</td><td>0.0001</td></tr><tr><td>Mann-Whitney U test</td><td>U = 11,381.5</td><td>0.0001</td></tr></table>

Table 7: The main results on US Market (S&P 500) under the AlphaEval framework. Bold is the highest, underlined is the second, random is only used as a reference value and is not involved in the comparison.  

<table><tr><td colspan="2">Method</td><td>Predictive↑</td><td>Stability↑</td><td>Robustness↑</td><td>Diversity↑</td><td>Logic↑</td></tr><tr><td></td><td>Random</td><td>0.006</td><td>0.962</td><td>0.899</td><td>0.976</td><td>63.0</td></tr><tr><td rowspan="2">GA-Based</td><td>GP</td><td>0.016</td><td>0.743</td><td>0.978</td><td>0.924</td><td>64.0</td></tr><tr><td>AutoAlpha</td><td>0.023</td><td>0.838</td><td>0.753</td><td>0.572</td><td>66.0</td></tr><tr><td rowspan="2">RL-Based</td><td>AlphaGen</td><td>0.010</td><td>0.770</td><td>0.584</td><td>0.425</td><td>58.0</td></tr><tr><td>AlphaQCM</td><td>0.011</td><td>0.995</td><td>0.994</td><td>0.687</td><td>61.0</td></tr><tr><td>GANs-Based</td><td>AlphaForge</td><td>0.019</td><td>0.839</td><td>0.949</td><td>0.994</td><td>62.5</td></tr><tr><td rowspan="2">LLMs-Based</td><td>FAMA</td><td>0.021</td><td>0.804</td><td>0.961</td><td>0.79</td><td>70.0</td></tr><tr><td>AlphaAgent</td><td>0.025</td><td>0.813</td><td>0.464</td><td>0.756</td><td>71.5</td></tr></table>

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/926e7e4f-b2e3-4ba3-8562-09782b0f5ea0/971bbfaa8daf34e9d350edbe38ff38736e915831d45dbd6af3ac2c2083c3a85f.jpg)  
Figure 4: Cumulative return trajectories of portfolios constructed under different values of  $\beta$  in the PPS formulation. The parameter  $\beta$  balances predictive power against factor quality dimensions. Moderate values ( $\beta = 0.5, 0.8$ ) yield superior performance compared to extreme values ( $\beta = 0, 1$ ), suggesting that an appropriate trade-off between predictive accuracy and robustness leads to more stable and effective alpha selection.

that higher PFS scores are strongly associated with lower drawdowns, validating the practical utility of PFS as a reliable risk-screening metric.

# E Extra Results

We evaluate all models except AlphaEvlove using AlphaEval on the S&P 500 dataset<sup>3</sup>. The results are in Table 7.

# F Sensitivity Analysis

To assess the robustness of the evaluation framework, sensitivity analyses were conducted on two key parameters: the weighting coefficient  $\beta$  in the Predictive Power Score (PPS), and the threshold for the Perturbation Fidelity Score (PFS).

As shown in Figure 4, varying  $\beta$  in the PPS formulation yields non-monotonic effects on cumulative portfolio returns. While moderate values (e.g.,  $\beta = 0.5$  and  $\beta = 0.8$ ) lead to stronger performance, extreme values ( $\beta = 0$  or  $\beta = 1$ ) result in diminished returns. This pattern suggests that incorporating multiple factor quality dimensions—rather than relying solely on predictive power—can lead to more robust alpha selection and better generalization.

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/926e7e4f-b2e3-4ba3-8562-09782b0f5ea0/53621f45b53b932da3561132cad745589136f59a5d653114523554d392d65a0d.jpg)  
Figure 5: Sensitivity analysis of the PFS threshold on downside risk. The upper panel shows the mean and median differences in maximum drawdown (MaxDD) between low-PFS and high-PFS factor groups across different PFS thresholds. The lower panel reports the corresponding  $p$ -values from t-tests and Mann-Whitney U tests. A clear reduction in MaxDD is observed for higher-PFS groups, with statistical significance achieved when the PFS threshold ranges from 0.8 to 0.9. These results validate the effectiveness of PFS in identifying more stable factors under noise and support its utility in risk-aware factor selection.

Figure 5 further examines the impact of the PFS threshold on downside risk. When comparing low-PFS and high-PFS factor groups, factors with higher PFS consistently exhibit lower maximum drawdown. The difference becomes statistically significant (p-value  $\dagger 0.05$ ) when the threshold lies between 0.8 and 0.9, confirming that PFS effectively captures stability under noise perturbation. Together, these findings demonstrate that the proposed metrics not only guide factor selection but also align with real-world risk control considerations.

# G Proof of DH as a Multicollinearity Detector

We formally justify that the proposed Diversity Entropy (DH) is inversely related to the degree of multicollinearity among alpha signals.

Theorem G.1. Let  $\{S^{(i)}\}_{i = 1}^{m}$  be  $m$  alpha signals represented as column vectors of equal length, and let  $C\in \mathbb{R}^{m\times m}$  be their sample covariance matrix. Let  $\lambda_1,\dots ,\lambda_m$  be the eigenvalues of  $C$ , and define the normalized spectral distribution as  $p_i = \frac{\lambda_i}{\sum_j\lambda_j}$ . The Diversity Entropy is defined as:

$$
\mathrm {D H} = \frac {- \sum_ {i = 1} ^ {m} p _ {i} \log p _ {i}}{\log m}.
$$

Then:

1.  $\mathrm{DH}\in [0,1]$  
2.  $\mathrm{DH} = 0$  if and only if the rank of  $C$  is 1 (i.e., all signals are perfectly collinear).  
3. Smaller values of DH imply stronger linear dependence among the signals (i.e., higher multicollinearity).

Proof. (1) The set  $\{p_i\}$  forms a valid probability distribution since  $\lambda_{i} \geq 0$  and  $\sum_{i} p_{i} = 1$ . The normalized Shannon entropy of any such distribution lies in [0, 1].

(2) If  $\operatorname{rank}(C) = 1$ , then  $C$  has only one non-zero eigenvalue, say  $\lambda_1 > 0$  and  $\lambda_2, \ldots, \lambda_m = 0$ . Then  $p_1 = 1$  and  $p_i = 0$  for  $i > 1$ , so  $\mathrm{DH} = 0$ .  
Conversely, if  $\mathrm{DH} = 0$ , then the entropy of  $\{p_i\}$  is zero, which only occurs when all the probability mass is concentrated at a single index, i.e.,  $p_i = 1$  for some  $i$ , implying all other eigenvalues are zero. Thus  $C$  is rank 1 and signals are linearly dependent.  
(3) When multicollinearity is strong, the signal vectors lie close to a low-dimensional subspace, and  $C$  becomes ill-conditioned or low-rank. Its eigenvalue spectrum becomes more skewed (i.e., concentrated), reducing entropy. Thus, lower DH reflects stronger redundancy among signals.

# H Details of LLMs

In this paper, for the implementation of FAMA and AlphaAgent, we use GPT-4o as the base model. For LLM used in FAMA, we set the max_tokens = 500, temperature=0.5. For Idea Agent in AlphaAgent, we set the temperature=1.0. For Factor Agent in AlphaAgent, we set the temperature=0.3. For Eval Agent in AlphaAgent, we set the temperature=0.4.

For the implementation of Logic Score, we use GPT-40 to judge the logic of alpha. We set the max_tokens = 1000, temperature=0.2, the prompt is following:

Below is a set of quantitative factor expressions designed using qlib syntax.

Please score each factor from 50 to 100 based on the rationality of financial market logic (full score), and provide the corresponding logical explanation.

When scoring, differences in scores can be larger: logical factors can receive very high scores, and vice versa.

We also prefer longer factors, as this aligns with the goal of automated search.

Factor list: {factorExpressions}

Please return a pure JSON array only, without any Markdown code blocks."

The array length should match the factor list, and each element should be an object containing:

- factor: the factor expression  
- score: numeric score (0-100)  
- explanation: a brief logical explanation

# I Limitations

While AlphaEval has advantages in terms of practicality and methodology, it also has limitations. First, the framework is designed to evaluate alphas, not complete trading

strategies. Second, some evaluation metrics-such as logistic scores based on LLMs-may introduce domain-specific biases, depending on the cues or models used. Finally, while AlphaEval is in principle generalizable across asset classes, our experiments have focused on the equity market and require further validation in other areas such as futures, options or multi-asset portfolios.

# Acknowledgments

This paper is partially supported by grants from the National Key Research and Development Program of China with Grant No. 2023YFC3341203 and the National Natural Science Foundation of China (NSFC Grant Number 62276002).

# References

Chen, D. 2023. Can i trust the explanations? investigating explainable machine learning methods for monotonic models. arXiv preprint arXiv:2309.13246.  
Chen, T.; Chen, W.; and Du, L. 2021. An empirical study of financial factor mining based on gene expression programming. In 2021 4th International Conference on Advanced Electronic Materials, Computers and Software Engineering (AEMCSE), 1113-1117. IEEE.  
Chen, T.; and Guestrin, C. 2016. XGBoost: A Scalable Tree Boosting System. In Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining, 785-794. ACM. ISBN 978-1-4503-4232-2.  
Cui, C.; Wang, W.; Zhang, M.; Chen, G.; Luo, Z.; and Ooi, B. C. 2021. AlphaEvolve: A Learning Framework to Discover Novel Alphas in Quantitative Investment. In Proceedings of the 2021 International Conference on Management of Data, 2208-2216. ACM. ISBN 978-1-4503-8343-1.  
Fama, E. F.; and French, K. R. 2015. A five-factor asset pricing model. Journal of financial economics, 116(1): 1-22.  
Jarvelin, K.; and Kekalainen, J. 2002. Cumulated gain-based evaluation of IR techniques. ACM Transactions on Information Systems (TOIS), 20(4): 422-446.  
Kakushadze, Z. 2016. 101 formulaic alphas. Wilmott, 2016(84): 72-81.  
Ke, G.; Meng, Q.; Finley, T.; Wang, T.; Chen, W.; Ma, W.; Ye, Q.; and Liu, T.-Y. 2017. LightGBM: A Highly Efficient Gradient Boosting Decision Tree. In Advances in Neural Information Processing Systems, volume 30. Curran Associates, Inc.  
Li, Z.; Song, R.; Sun, C.; Xu, W.; Yu, Z.; and Wen, J.-R. 2024. Can Large Language Models Mine Interpretable Financial Factors More Effectively? A Neural-Symbolic Factor Mining Agent Model. In Ku, L.-W.; Martins, A.; and Srikumar, V., eds., Findings of the Association for Computational Linguistics: ACL 2024, 3891-3902. Bangkok, Thailand: Association for Computational Linguistics.  
Rane, N.; Choudhary, S.; and Rane, J. 2023. Explainable Artificial Intelligence (XAI) approaches for transparency and

accountability in financial decision-making. Available at SSRN 4640316.  
Ravi, V.; Srivastava, V. K.; Singh, M. P.; Burila, R. K.; Kassetty, N.; Vardhineedi, P. N.; Pasam, V. R.; Prova, N. N. I.; and De, I. 2025. Explainable AI (XAI) for Credit Scoring and Loan Approvals. arXiv.  
Ren, T.; Zhou, R.; Jiang, J.; Liang, J.; Wang, Q.; and Peng, Y. 2024. RiskMiner: Discovering Formulaic Alphas via Risk Seeking Monte Carlo Tree Search. ArXiv:2402.07080 [q-fin].  
Rudin, C. 2019. Stop Explaining Black Box Machine Learning Models for High Stakes Decisions and Use Interpretable Models Instead. arXiv:1811.10154.  
Sepulveda, E.; Vandervorst, F.; Baesens, B.; and Verdonck, T. 2025. Enhancing explainability in real-world scenarios: towards a robust stability measure for local interpretability. Expert Systems with Applications, 274.  
Shi, H.; Song, W.; Zhang, X.; Shi, J.; Luo, C.; Ao, X.; Arian, H.; and Seco, L. A. 2025. Alphaforge: A framework to mine and dynamically combine formulaic alpha factors. In Proceedings of the AAAI Conference on Artificial Intelligence, volume 39, 12524-12532.  
Tang, Z.; Chen, Z.; Yang, J.; Mai, J.; Zheng, Y.; Wang, K.; Chen, J.; and Lin, L. 2025. AlphaAgent: LLM-Driven Alpha Mining with Regularized Exploration to Counteract Alpha Decay. arXiv:2502.16789 [cs].  
Tatsat, H.; and Shater, A. 2025. Beyond the Black Box: Interpretability of LLMs in Finance. arXiv:2505.24650.  
Wang, S.; Kong, H.; Guo, J.; Hua, F.; Qi, Y.; Zhou, W.; Zheng, J.; Wang, X.; Ni, L. M.; and Guo, J. 2025. Quant-Bench: Benchmarking AI Methods for Quantitative Investment. arXiv:2504.18600.  
Wang, Y.; Wang, L.; Li, Y.; He, D.; Liu, T.-Y.; and Chen, W. 2013. A Theoretical Analysis of NDCG Type Ranking Measures. arXiv:1304.6480.  
Xu, F.; Yin, Y.; Zhang, X.; Liu, T.; Jiang, S.; and Zhang, Z. 2024.  $\S\backslash$ text{Alpha} $^{\wedge}2\$$ : Discovering Logical Formulaic Alphas using Deep Reinforcement Learning. ArXiv:2406.16505 [cs, q-fin].  
Yang, X.; Liu, W.; Zhou, D.; Bian, J.; and Liu, T.-Y. 2020. Qlib: An AI-oriented Quantitative Investment Platform. arXiv:2009.11189.  
Yu, S.; Xue, H.; Ao, X.; Pan, F.; He, J.; Tu, D.; and He, Q. 2023. Generating Synergistic Formulaic Alpha Collections via Reinforcement Learning. In Proceedings of the 29th ACM SIGKDD Conference on Knowledge Discovery and Data Mining, 5476-5486. ACM. ISBN 9798400701030.  
Zhang, T.; Li, Y.; Jin, Y.; and Li, J. 2020. AutoAlpha: an Efficient Hierarchical Evolutionary Algorithm for Mining Alpha Factors in Quantitative Investment. arXiv:2002.08245 [q-fin].  
Zhao, J.; Zhang, C.; Qin, M.; and Yang, P. 2024. QuantFactor REINFORCE: Mining Steady Formulaic Alpha Factors with Variance-bounded REINFORCE. ArXiv:2409.05144.  
Zhu, Z.; and Zhu, K. 2025. AlphaQCM: Alpha Discovery in Finance with Distributional Reinforcement Learning. In

Forty-second International Conference on Machine Learning.