# CAT-Net: A Cross-Attention Tone Network for Cross-Subject EEG-EMG Fusion Tone Decoding

Anonymous submission

# Abstract

Brain-computer interface (BCI) speech decoding has emerged as a promising tool for assisting individuals with speech impairments. In this context, the integration of electroencephalography (EEG) and electromyography (EMG) signals offers strong potential for enhancing decoding performance. Mandarin tone classification presents particular challenges, as tonal variations convey distinct meanings even when phonemes remain identical. In this study, we propose a novel cross-subject multimodal BCI decoding framework that fuses EEG and EMG signals to classify four Mandarin tones under both audible and silent speech conditions. Inspired by the cooperative mechanisms of neural and muscular systems in speech production, our neural decoding architecture combines spatial-temporal feature extraction branches with a cross-attention fusion mechanism, enabling informative interaction between modalities. We further incorporate domain-adversarial training to improve cross-subject generalization. We collected 4,800 EEG trials and 4,800 EMG trials from 10 participants using only twenty EEG and five EMG channels, demonstrating the feasibility of minimal-channel decoding. Despite employing lightweight modules, our model outperforms state-of-the-art baselines across all conditions, achieving average classification accuracies of  $87.83\%$  for audible speech and  $88.08\%$  for silent speech. In cross-subject evaluations, it still maintains strong performance with accuracies of  $83.27\%$  and  $85.10\%$  for audible and silent speech, respectively. We further conduct ablation studies to validate the effectiveness of each component. Our findings suggest that tone-level decoding with minimal EEG-EMG channels is feasible and potentially generalizable across subjects, contributing to the development of practical BCI applications.

# Introduction

Brain-computer interface (BCI) speech decoding represents a transformative technology for individuals with speech impairments caused by stroke, ALS, and brainstem injuries (Brumberg et al. 2010). Among tonal languages, Mandarin Chinese presents unique challenges due to its four distinct tones, which fundamentally alter word meanings despite identical phonemes. The development of effective tone classification systems is crucial for creating practical BCI communication interfaces that can operate effectively in Chinese-speaking populations.

Electroencephalography (EEG) has emerged as a promising non-invasive technique for neural speech decoding, of

fering excellent temporal resolution and portability advantages (Sharon et al. 2020; Dash, Ferrari, and Wang 2021). EEG captures neural activities associated with speech planning, phonological processing, and auditory feedback mechanisms. However, extracting Mandarin tones from EEG signals presents significant challenges due to the subtle and spatially distributed nature of pitch-related neural signals. Traditional EEG systems suffer from limited spatial resolution, resulting in high misclassification rates, particularly for perceptually challenging tone pairs such as Tone 2 (rising) and Tone 4 (falling), which share similar pitch contour characteristics and are frequently confused in both neural decoding and perceptual studies (Li, Pun, and Chen 2021).

To address these limitations, researchers have increasingly explored multimodal approaches by integrating surface electromyography (sEMG) signals from facial and jaw muscles during both audible and silent speech conditions (Barrientos Rojas et al. 2022). EMG provides complementary articulatory information about muscle activation patterns that directly correlate with tone production mechanisms. The activation of specific muscle groups, including the zygomatic and masseter muscles, produces distinct patterns corresponding to different pitch contours in Mandarin tones. By combining EEG and EMG signals, researchers can simultaneously monitor neural speech intentions and peripheral articulatory execution, potentially improving decoding accuracy across both overt and covert speech conditions. In recent studies, Li et al. demonstrated that fusing EEG and EMG signals can lead to more robust silent speech recognition systems (Li et al. 2023).

Despite promising results, current EEG-EMG fusion systems face several critical limitations. First, existing approaches typically require high-density electrode configurations with numerous EEG channels and multiple EMG sensors, making them impractical for daily use due to setup complexity and user discomfort (Zhang et al. 2024). Second, most current systems lack effective mechanisms for capturing the intricate interactions between neural and muscular signals, often relying on simple concatenation or basic fusion strategies. Third, and most importantly, these systems demonstrate poor generalization capabilities across different users, with performance degrading substantially when applied to unseen subjects due to anatomical differences, electrode impedance variations, and individual cortical ac

tivation patterns.

The cross-subject generalization challenge is particularly critical for practical BCI applications, as clinical systems must function reliably across diverse user populations without requiring extensive individual calibration (Chen et al. 2025; Lee and Lee 2022). Current approaches show significant performance drops when transitioning from within-subject to cross-subject evaluation scenarios, highlighting the need for more robust domain adaptation strategies.

To address these challenges, we introduce CAT-Net, [C]ross-[A]tention [T]one Net, a novel multimodal fusion framework that integrates EEG and EMG signals for the classification of Mandarin tones. Our approach makes several key contributions: (1) We develop a cross-attention mechanism inspired by Transformer architectures (Vaswani et al. 2017) that enables sophisticated bidirectional interaction between EEG and EMG modalities, moving beyond simple concatenation to capture complex neural-muscular coordination patterns; (2) We demonstrate effective tone classification using a minimal channel configuration of only 20 EEG channels and 5 EMG channels, selected through attention-based channel importance analysis; (3) We incorporate domain adaptation techniques including gradient reversal layers (Ganin et al. 2016) to enhance cross-subject generalization capabilities; (4) We provide comprehensive evaluation across both audible and silent speech conditions, demonstrating the system's versatility for different communication scenarios.

# Related Work

# Neural Speech Decoding

EEGNet and DeepConvNet have been widely used as baseline architectures for EEG-based speech decoding tasks due to their lightweight design and strong feature extraction capabilities (Lawhern et al. 2018; Schirrmeister et al. 2017). These models have demonstrated promising results in brain-computer interface (BCI) applications, particularly for assisting individuals with speech impairments (Brumberg et al. 2010). For Mandarin tone classification, Li et al. (Li, Pun, and Chen 2021) achieved  $42.9\%$  accuracy using Riemannian manifold features, while Wang et al. (Wang et al. 2023a) improved the accuracy to  $68\%$  with end-to-end CNNs. However, EEG-only approaches suffer from limited spatial resolution and high artifact susceptibility, particularly when distinguishing similar tones like Tone 2 and Tone 4.

EMG signals provide complementary articulatory information that directly correlates with speech production (Bharali et al. 2024). Wu et al. achieved  $90.76\%$  accuracy on Mandarin phrase classification using parallel Inception CNNs with EMG (Wu et al. 2022). Additionally, Janke and Diener demonstrated that facial surface electromyographic (sEMG) signals can be directly transformed into audible speech, enabling silent speech communication while preserving critical paralinguistic cues (Janke and Diener 2017). These findings highlight the potential of EEG and EMG as viable modalities for decoding speech, especially in scenarios where traditional acoustic signals are unavailable or impaired.

# Multimodal Fusion and Attention Mechanisms

Traditional multimodal fusion employs concatenation or late fusion, which fails to capture temporal dependencies and cross-modal interactions during speech production. Saha and Fels (Saha and Fels 2019) demonstrated that attention-based feature selection significantly improves EEG-based imagined speech decoding, achieving  $23.45\%$  improvement over baselines through hierarchical attention mechanisms on joint variability matrices. Li et al. (Li et al. 2023) trained sequence-to-sequence decoders that transform the combined EEG-sEMG signals collected during silent speech into audible speech, and resulting audio transcripts showed a mean character-error rate (CER) of  $7.22\%$  across eight speakers. However, these approaches either focus on single-modality self-attention mechanisms or employ simple concatenation-based fusion, without capturing the bidirectional interactions between multiple inputs.

Cross-attention mechanisms, inspired by Transformers (Vaswani et al. 2017), have shown success in capturing bidirectional interactions between modalities. Tang et al. (Tang et al. 2025) applied cross-attention to EMG and accelerometer data for tremor classification, outperforming single-modality baselines. Speech-related applications pose unique challenges that demand advanced attention mechanisms to capture neural-muscular interactions. Our cross-attention framework enables EEG and EMG to dynamically attend to each other's key features, going beyond simple concatenation to model the coordination essential for tone classification.

# Cross-Subject Generalization

Subject variability remains a key challenge for BCI speech systems. EEG and EMG signal patterns differ highly across individuals due to anatomical, physiological, and electrode placement differences, often causing a model to fail on unseen subjects. General domain adaptation frameworks have shown that treating multiple sources as a unified domain can be suboptimal (Zhu, Zhuang, and Wang 2019). For EEG and EMG specific applications, Zhang et al. apply a conditional domain adversarial network to EMG-based silent speech recognition, while Zhao et al. introduce DRDA, a domain discriminator trained adversarially, to encourage the feature extractor to learn domain-invariant representations, thereby improving generalization to unseen subjects or sessions (Zhang et al. 2023; Zhao et al. 2021). These approaches underscore the importance of learning features that capture task-relevant information while minimizing subject-specific variance. Inspired by this, our CAT-Net integrates domain-adversarial training into its architecture to explicitly disentangle class-discriminative features from subject-dependent patterns. This enables the model to maintain high performance when deployed to new subjects, particularly enhancing accuracy on abnormal unseen subjects, which is a critical requirement for practical BCI systems.

# Methods

To effectively model the neural-muscular coordination in speech, we propose a model that we call CAT-Net, [C]ross

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/0fbade29-7e08-46b4-b6eb-0b1f215d6f67/915a3d3454fc7acb380f81f852d3fbc4bb39edc2ee67a678a25551a95ccf104d.jpg)  
Figure 1: The architecture of our proposed CATNet.

[A]tention [T]one Net, a three-stage architecture designed for multimodal EEG-EMG fusion (Fig. 1). First, spatial-temporal features are extracted independently from EEG and EMG signals. Second, a cross-attention module, inspired by the Transformer architecture (Vaswani et al. 2017), enables dynamic information exchange between modalities, allowing each to attend to the most informative features of the other. Finally, the fused features serve dual purposes: they are directly fed to a tone classifier to predict the four Mandarin tones, and simultaneously passed through a gradient reversal layer to a domain discriminator that encourages subject-invariant feature learning. In addition, we leverage SHAP (SHapley Additive exPlanations) values to interpret the model's decision process and quantify the relative contributions of EEG and EMG features (see Appendix D).

# Signal Inputs

Let  $X_{i} = \{X_{i}^{e}, X_{i}^{m}\}_{i=1}^{n}$  denote the paired electrophysiological recordings for trial  $i$ , where the superscripts  $e$  and  $m$  stand for EEG and EMG, respectively. The labels are  $Y_{i} = \{Y_{i}^{t}, Y_{i}^{s}\}_{i=1}^{n}$ , with  $Y_{i}^{t} \in \{1,2,3,4\}$  encoding the Mandarin tone and  $Y_{i}^{s}$  identifying the speaker. After preprocessing, each trial is represented by the sequence  $x = (x_{1},\ldots,x_{T}) \in \mathbb{R}^{2C_{e} + 2C_{m}}$  with  $T = 500$ , where  $C_{e}$  and  $C_{m}$  are the numbers of EEG and EMG channels. Every raw channel is augmented with its first-order temporal difference  $\Delta x_{t} = x_{t} - x_{t-1}$ , a finite-difference operator that accentuates rapid transients, improves stationarity, and has been shown to boost decoding accuracy in both EEG- and EMG-based BCIs (Andreou and Poli 2016; Phinyomark et al. 2013). Because  $\Delta x_{t}$  is undefined at  $t = 1$ , the effective sequence length becomes  $T' = T - 1 = 499$ ; concatenating the original and differential streams explains the factor 2 in the feature dimension  $2C_{e} + 2C_{m}$ .

# Spatial and Temporal Encoders

For each of the modalities of EEG and EMG, CAT-Net needs to first encode their spatial and temporal features. For spatial, we use two 1x1 pointwise Conv1D layers. This means we apply a kernel with size of  $1 \times 2C_{EEG}$  or  $EMG \times F$ , where  $F$  is the feature dimension of size 64 and 128, to each individual timestep  $t$ .

$$
\mathbf {H} _ {t} = \operatorname {R e L U} \left(X _ {t} W _ {\text {c o n v}}\right) \in \mathbb {R} ^ {1 \times F} \tag {1}
$$

Intuitively, this means each column of the kernel weight matrix  $W_{conv}$  learns a spatial combination of our EEG or EMG channels into a feature in  $F$ . A 1D MaxPooling layer with a kernel size of 2 and stride of 2 halves the sequence dimension from 499 to 249, preserving key signal features like neural spikes while reducing computational complexity. To reduce the noise inherent in EEG & EMG data, we adopt the channel attention from CBAM (Woo et al. 2018) to re-weight feature importance. We apply a global average pooling to capture general channel scales and global max pooling to capture spikes across our feature representations.  $s_a = \text{GlobalAveragePooling}(\mathbf{H}) \in \mathbb{R}^F$  and  $s_m = \text{GlobalMaxPooling}(\mathbf{H}) \in \mathbb{R}^F$ . We then pass  $s_a$  and  $s_m$  to dense layers with sigmoid activation, normalizing the outputs to 0 to 1,  $s_a' = \text{sigmoid}(W_2\text{ReLU}(W_1s_a))$ . Similarly,  $s_b' = \text{sigmoid}(W_2\text{ReLU}(W_1s_m))$ . To combine these two, we perform a simple sum,  $s' = s_a' + s_b' \in \mathbb{R}^F$ . The final weights are then broadcasted across the time dimension  $T$ .

$$
\tilde {\mathbf {H}} = s ^ {\prime} \odot \mathbf {H} \in \mathbb {R} ^ {T \times F} \tag {2}
$$

We then use BiLSTM to model temporal dynamics with the same output of 64 features, as it captures long-range dependencies and bidirectional patterns essential for detecting tonal variations, while being more stable and data-efficient than a full Transformer encoder. Due to having both a forward LSTM and backwards LSTM and concatenating their outputs, the final output is of shape  $\mathbf{Z} \in \mathbb{R}^{T \times 2F}$ .

# Algorithm 1: Single training iteration for CAT-Net

Input: EEG mini-batch  $\tilde{X}^e$ , EMG mini-batch  $\tilde{X}^m$ , tone labels  $\tilde{Y}^t$ , subject labels  $\tilde{Y}^s$

Parameter: modality-specific encoders  $\mathcal{E}_{\theta}^{e}$  and  $\mathcal{E}_{\theta}^{m}$  (same arch, different weights); cross-attention module XAttn; tone classifier  $\mathcal{C}_{\phi}$ ; domain discriminator  $\mathcal{D}_{\psi}$ ; weights  $\lambda_{\mathrm{dom}}$ ; focal hyper- $\gamma$ ,  $\alpha$

Output: losses  $\mathcal{L}_{\mathrm{focal}},\mathcal{L}_{\mathrm{dom}}$

1:  $Z^{(e)}\leftarrow \mathcal{E}_{\theta}^{e}\left(\tilde{X}^{e}\right)$  
2:  $Z^{(m)}\gets \mathcal{E}_{\theta}^{m}(\tilde{X}^{m})$  
3:  $C^{(e)}\gets \mathrm{XAttn}(Q = Z^{(e)},K = Z^{(m)},V = Z^{(m)})$  
4:  $C^{(m)}\gets \mathrm{XAttn}(Q = Z^{(m)},K = Z^{(e)},V = Z^{(e)})$  
5:  $Z \gets \operatorname{Fuse}\left(C^{(e)}, C^{(m)}\right)$  
6:  $\hat{Y}^t\gets \mathcal{C}_{\phi}(Z)$  
7:  $\dot{Y}^s\gets \mathcal{D}_{\psi}\bigl (\mathrm{GRL}_{\lambda_{\mathrm{dom}}}(Z)\bigr)$  
8:  $\mathcal{L}_{\mathrm{focal}}\gets \mathrm{FocalLoss}(\hat{Y}^t,\tilde{Y}^t)$  
9:  $\mathcal{L}_{\mathrm{dom}}\gets$  CrossEntropy  $(\hat{Y}^{s},\hat{Y}^{s})$  
10:  $\mathcal{L} = \mathcal{L}_{\mathrm{focal}} + \lambda_{\mathrm{dom}}\mathcal{L}_{\mathrm{dom}}$  
11: Back-propagate and update  $\theta, \xi, \phi, \psi$  with Adam; update each  $c_k$  with EMA  
12: return  $\mathcal{L}_{\mathrm{focal}}$ ,  $\mathcal{L}_{\mathrm{dom}}$

# Cross-Modal Attention Fusion

For the encodings above, we apply the same operations to both EEG and EMG, each has its unique set of weights. Thus, we have inputs  $\mathbf{Z}^{EEG},\mathbf{Z}^{EMG}$  to our cross attention layer. For each of these input we have three weight matrices  $W_{Q},W_{K}\in \mathbb{R}^{2F\times K};W_{V}\in \mathbb{R}^{2F\times V}$  and corresponding outputs  $Q^{(e,m)} = \mathbf{Z}^{(e,m)}W_{Q}^{(e,m)}\in \mathbf{R}^{T\times K}$ . We let EEG query the key and value outputs of EMG and vice versa (Algorithm 1, lines 3-4).

$$
\mathbf {C} ^ {(e, m)} = \operatorname {M H A} \left(Q ^ {(e, m)}, W ^ {(m, e)}, K ^ {(m, e)}\right) \tag {3}
$$

For each of EEG and EMG, we use a Multi-Head Cross Attention layer with 4 heads and dimension  $K = V = 32$ . The final output  $\mathbf{C}^{(e,m)}$  is of shape  $T \times 128$ . We apply Layer Normalization to prevent exploding gradients. We then use a global avg pooling and global max pooling to capture activations and spikes across time,  $P_{avg} = \text{GlobalAvgPool}(C) \in \mathbb{R}^{1 \times 128}$  and concatenate them,  $P = \text{Concat}(P_{avg}, P_{max}) \in \mathbb{R}^{1 \times 256}$ . This passes through a simple Dense layer mapping the 256 to 128, then finally is used in our Tone classifier to predict the four Mandarin tones  $y \in \{1, 2, 3, 4\}$ .

# Domain Discriminator and Loss Functions

To make CAT-Net maintain accuracy on unseen subjects, we attach a domain-discriminator head to the fused feature  $\mathbf{f} \in \mathbb{R}^{128}$  during training. A gradient-reversal layer (Ganin et al. 2016) leaves the forward pass unchanged but flips the sign of the gradient,  $\mathcal{R}_{\lambda}(\mathbf{f}) = \mathbf{f}, \frac{\partial \mathcal{R}_{\lambda}}{\partial \mathbf{f}} = -\lambda \mathbf{I}$  so that the discriminator learns to predict the subject label  $d$  while the backbone is forced toward subject-invariant representations. The network is trained with three losses (Algorithm 1, lines 8-15):

- Focal loss  $\mathcal{L}_{\mathrm{focal}}$  (Lin et al. 2017) on the tone log-its, with  $\gamma = 2$  and class-balancing vector  $\alpha =$

(0.2, 0.3, 0.2, 0.3). Our loss weighting strategy considers tone-level confusion patterns: more confused tones, such as tone 2 and tone 4, are emphasized to enhance discrimination, while less confused tones (e.g., tone 1 and tone 3) are still balanced to prevent bias.

- Domain Discriminator  $\mathcal{L}_{\mathrm{dom}}$  on the GRL-filtered branch, promoting invariance across the ten subjects.

The total objective is a weighted sum which improves leave-one-subject-out accuracy and tightens class clusters.

$$
\mathcal {L} = \mathcal {L} _ {\text {f o c a l}} + 0. 0 5 \mathcal {L} _ {\text {d o m}} + (0. 2, 0. 3, 0. 2, 0. 3) \mathcal {L} _ {\text {c e n t}} \tag {4}
$$

# Experiment

# Experiment Setup

Dataset Ten healthy adult participants (age range: 24-35 years) were recruited for this study. To minimize potential confounding factors, all participants were instructed to abstain from consuming coffee, alcohol, or any other substances that might influence their neurophysiological states for 24 hours before the experimental session. Additionally, participants were required to: (1) maintain adequate sleep duration the night before testing; (2) thoroughly cleanse their scalp to ensure optimal electrode contact; and (3) review and sign informed consent documents. The study protocol was approved by our institutional ethics committee and strictly followed the ethical guidelines outlined in the Declaration of Helsinki (World Medical Association 2013).

Data Collection The experimental paradigm employed four phonologically distinct Mandarin tones, with each tonal category represented by 30 carefully selected Chinese characters that were balanced for lexical frequency and phonological characteristics. Each character were presented four times in a pseudorandomized sequence to prevent habituation effects, with complete counterbalancing of presentation order across all tonal categories (Fig. 2a). During each trial, characters were displayed centrally on the screen for 1.5 seconds, during which participants performed either silent or audible articulation according to the experimental condition, followed by a jittered inter-stimulus interval (1.5-3 seconds) to minimize anticipatory neural responses. The complete stimulus set was presented in both articulation modes, with all participants completing both conditions. Neural activity was recorded using a high-density 64-channel NeuSen W wireless EEG system (Neuracle Technologies, China) synchronized with electromyographic (EMG) recordings from five orofacial muscles (the right buccinator, right cervical trapezius, left buccinator, left cervical trapezius, and mentalis). All physiological signals were acquired at  $1000\mathrm{Hz}$  sampling frequency. The experimental protocol continued until all 480 trials (4 tones  $\times$  30 characters  $\times$  4 repetitions) were completed in both articulation conditions.

Preprocessing For EEG signal preprocessing, the raw signals from valid channels were first downsampled to  $500\mathrm{Hz}$  to improve computational efficiency. A fourth-order Butterworth bandpass filter was applied for frequency band extraction, followed by a  $50\mathrm{Hz}$  notch filter to eliminate power line interference. Common average referencing (CAR) was

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/0fbade29-7e08-46b4-b6eb-0b1f215d6f67/87bda32a8121c7eb51180cd6510723a609d0e1b1286111e37d1ce72c68fccbfd.jpg)  
(a)

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/0fbade29-7e08-46b4-b6eb-0b1f215d6f67/4a05c7c9d5d61144956cce8a6dac86639b6163b1bd42e157724926f45a0d61e6.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/0fbade29-7e08-46b4-b6eb-0b1f215d6f67/b230e79924195bc23c4cbb56796485334fbb83626c1f5e59ede93d78b1069995.jpg)  
(b)

employed to reduce common-mode noise across channels. Subsequently, independent component analysis (ICA) was performed to identify and remove ocular (EOG) and muscular (EMG) artifacts. Epochs were extracted from  $(-2\mathrm{s}, 2\mathrm{s})$  relative to stimulus onset, with baseline correction applied using the pre-stimulus interval  $(-2$  to  $0\mathrm{s})$  to eliminate baseline drift. For EMG signals preprocessing, the EMG signals were downsampled to  $500\mathrm{Hz}$  to match the EEG sampling rate. A fourth-order Butterworth bandpass filter was applied, followed by a  $50\mathrm{Hz}$  notch filter to remove power line interference. Common noise was reduced using common average referencing (CAR). Data epochs were extracted from  $(-2\mathrm{s}, 2\mathrm{s})$  relative to stimulus onset, and baseline correction was performed to minimize drift.

# Channel Selection

To identify the most informative EEG channels contributing to tonal classification and improve training efficacy, we incorporated a Channel-Attention block in the early stage of the EEG branch. Inspired by the channel attention mechanism in CBAM (Woo et al. 2018), we apply a global average and max pooling-based gating module to adaptively re-weight each EEG channel. These weights reflect the relative importance assigned to each channel during the classification process and can be aggregated across samples to identify the most informative electrodes. After training, we visualized the normalized attention weights on a 2D topographic scalp map (Fig. 3). As shown, channels located in the frontal, central, and parietal regions exhibit stronger at

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/0fbade29-7e08-46b4-b6eb-0b1f215d6f67/0e4cff44284cc5d50e58b12f9e8dc2483412895bf5d3e58b31adab97dafe4533.jpg)  
Figure 2: Experimental paradigm. (a) Stimulus design showing four tone categories, with thirty distinct pronunciation characters per tone category. Each pronunciation character was presented four times throughout the experiment. (b) Schematic representation of the experimental procedure, illustrating randomized character presentation in both silent and audible modes.  
Figure 3: EEG channel weight calculated by Channel-Attention block.

tention responses, suggesting greater contributions to tone classification. This finding is consistent with prior neurophysiological studies that have highlighted the involvement of the prefrontal and parietal cortices in tone and syllable perception (Ni et al. 2023), while our results further emphasize the potential role of central regions.

<table><tr><td>Channel</td><td>Tone 1</td><td>Tone 2</td><td>Tone 3</td><td>Tone 4</td><td>Average</td><td>Kappa</td></tr><tr><td>5</td><td>99.42</td><td>79.60</td><td>85.17</td><td>82.36</td><td>86.92</td><td>0.8249</td></tr><tr><td>10</td><td>98.68</td><td>80.80</td><td>86.24</td><td>81.29</td><td>87.02</td><td>0.8251</td></tr><tr><td>20</td><td>98.67</td><td>83.64</td><td>87.29</td><td>83.10</td><td>88.08</td><td>0.8415</td></tr><tr><td>Full</td><td>99.12</td><td>83.99</td><td>88.25</td><td>84.67</td><td>88.45</td><td>0.8496</td></tr></table>

Table 1: Performance comparisons under different channel numbers.  $(\%)$  We list the ranked weighted channels in the Appendix B.

Based on this channel attention selection, we conduct experiments on the balance of channels and training efficacy, finding the least EEG channel to train without significantly lowering our prediction accuracy. In Table 1, we select the top five, ten, and twenty channels with the highest weights calculated by channel attention and compare them with the full channels' accuracy to investigate the balance between model efficacy and accuracy. Based on the results from Table 1, we observe that training with 20 channels reaches a balance between trimming less informative channels and high accuracy. Thus, subsequent experiments will primarily focus on models utilizing a reduced set of 20 EEG channels in the frontal, central, and parietal brain regions.

# Baseline Comparisons

K-Fold Cross Validation To validate the accuracy of our proposed EEG-EMG fusion model, we compared our algorithms in both silent and audio conditions against seven main state-of-the-art EEG decoding algorithms, including End-to-End CNN (Wang et al. 2023b), VLAAI (Accou et al. 2023),

<table><tr><td rowspan="2">Method</td><td colspan="2">Tone 1</td><td colspan="2">Tone 2</td><td colspan="2">Tone 3</td><td colspan="2">Tone 4</td><td colspan="2">Macro Avg</td></tr><tr><td>F</td><td>R</td><td>F</td><td>R</td><td>F</td><td>R</td><td>F</td><td>R</td><td>F</td><td>R</td></tr><tr><td>EEGNet</td><td>98.27</td><td>98.92</td><td>80.14</td><td>77.33</td><td>85.66</td><td>86.58</td><td>76.95</td><td>78.33</td><td>85.29</td><td>85.26</td></tr><tr><td>DeepConvNet</td><td>93.52</td><td>85.17</td><td>83.91</td><td>85.18</td><td>87.53</td><td>91.17</td><td>80.93</td><td>80.08</td><td>86.56</td><td>86.64</td></tr><tr><td>GAT</td><td>97.25</td><td>97.88</td><td>75.21</td><td>67.15</td><td>81.94</td><td>89.93</td><td>77.87</td><td>78.55</td><td>83.62</td><td>83.60</td></tr><tr><td>CATNet</td><td>99.54</td><td>99.83</td><td>81.45</td><td>80.36</td><td>87.91</td><td>87.58</td><td>82.54</td><td>84.33</td><td>88.08</td><td>88.06</td></tr></table>

Table 2: Comparison results on each tone's F-1 score and recall with three baseline methods with ranked highest average precisions. "F" and "R" represent "F1-score" and "Recall" respectively. The results are in the silent speech condition. All numbers are in %.  

<table><tr><td>Method</td><td>Tone1</td><td>Tone2</td><td>Tone3</td><td>Tone4</td><td>Average</td><td>Kappa</td></tr><tr><td>ETE-CNN</td><td>71.15</td><td>69.16</td><td>46.59</td><td>48.18</td><td>57.33</td><td>0.3725</td></tr><tr><td>VLAAI</td><td>94.21</td><td>39.34</td><td>69.84</td><td>49.98</td><td>61.12</td><td>0.5515</td></tr><tr><td>EEGNet</td><td>98.10</td><td>83.15</td><td>84.75</td><td>75.62</td><td>85.29</td><td>0.8037</td></tr><tr><td>DeepConvNet</td><td>99.57</td><td>82.69</td><td>83.75</td><td>81.79</td><td>86.56</td><td>0.8125</td></tr><tr><td>FBCSP+SVM</td><td>87.30</td><td>41.01</td><td>39.04</td><td>37.24</td><td>51.65</td><td>0.3553</td></tr><tr><td>GAT</td><td>97.72</td><td>73.18</td><td>88.56</td><td>74.33</td><td>83.62</td><td>0.7888</td></tr><tr><td>DRDA</td><td>99.71</td><td>83.27</td><td>80.22</td><td>61.01</td><td>81.23</td><td>0.7802</td></tr><tr><td>CATNet</td><td>98.67</td><td>83.64</td><td>87.27</td><td>83.10</td><td>88.08</td><td>0.8415</td></tr></table>

Table 3: Tone precision with baseline comparisons in the silent speech condition. ETE-CNN represents End-to-End CNN. Average Precision and Kappa metrics are employed in the table. The best results in each column are highlighted in bold, and the second-best are underlined. The results are under 20 EEG channels and the silent speech condition.

EEGNet (Lawhern et al. 2018), DeepConvNet (Schirrmeister et al. 2017), FBCSP+SVM (Ang et al. 2008; Cortes and Vapnik 1995), GAT (Song et al. 2023), and DRDA (Zhao et al. 2021). We reproduced these algorithms on our datasets and compared their performance with our proposed CATNet model. For algorithms that are not utilizing EMG signals, we concatenate EEG and EMG signals as input to the model. We use average precision and kappa values as metrics. To mitigate overfitting and ensure robust performance evaluation, we employed 5-fold cross-validation during model training and testing. For brevity, we present the results for the audio speech condition in Appendix C. The subsequent analysis centers on model performance under the silent speech condition.

As shown in Table 3, our proposed method achieves the highest average accuracy of  $88.08\%$  and kappa value of 0.8415 in the silent speech condition. For audio speech, we achieve  $87.83\%$  accuracy with kappa value of 0.8377. Both results outperform all baseline models. In particular, CATNet demonstrates superior performance on the challenging Tone 2 and Tone 4, which are traditionally difficult to distinguish due to their subtle frequency contours.

Table 2 presents F1 scores and recall for comprehensive evaluation. The three baselines are selected based on their high average precision in Table 3. CATNet achieves the highest F1 and recall for Tone 1 (F=99.54, R=99.83) and Tone 4 (F=82.54, R=84.33). Compared to DeepConvNet, CATNet improves Tone 4 recall (84.33 vs. 80.08) and

achieves stronger macro-averaged performance (F1=88.08, R=88.06). While DeepConvNet shows slightly higher Tone 2 performance, CATNet achieves better precision (83.64 vs. 82.69), indicating fewer false alarms and more conservative predictions beneficial for high-stakes scenarios. The consistent performance across tones confirms that CATNet provides superior discriminative and generalizable representations for tone-level silent speech decoding.

Cross-Subject Calibration In general, EEG and EMG signals in BCI applications exhibit strong cross-subject variability, which poses significant challenges to model generalization on unseen individuals. To address this limitation, we conduct cross-subject evaluations to assess the transferability of our proposed model across different participants. We used a standard LOSO (Leave-One-Subject-Out) training strategy. We withheld data from a single subject as the test set and used the nine remaining subjects' data for training. Table 4 shows the results in silent speech conditions, and audio speech baseline comparisons are in Appendix C.

The results demonstrate our model's strong generalization ability under cross-subject evaluation, with accuracy dropping slightly  $2.98\%$  from  $88.08\%$  to  $85.10\%$ . In contrast, previously strong-performing baselines exhibit greater deviation in accuracy, indicating a weakness in the model's performance on unseen subjects. For example, EEGNet and DeepConvNet experience accuracy drops of  $7.5\%$  and  $6.08\%$ , respectively. Notably, the accuracy for each subject, except S9 (0.84% lower), outperforms the second-best baseline by an average of  $2.88\%$  across the remaining subjects, further confirming our significant superiority across all subjects. Similarly, our model accuracy dropped from  $87.83\%$  to  $83.27\%$  in the audio speech condition, while other baseline models also suffer from greater deviation. Furthermore, our model shows strong improvement in abnormal subjects such as S1(6.8% higher than the second-best baseline), S3(6.25% higher), and S4(2.5% higher), where baseline models struggle to generalize the learned features to abnormal individuals. Therefore, it can be shown that our proposed method is capable of handling individual differences and generating stable accuracy even with abnormal subjects' data.

<table><tr><td>Method</td><td>S1</td><td>S2</td><td>S3</td><td>S4</td><td>S5</td><td>S6</td><td>S7</td><td>S8</td><td>S9</td><td>S10</td><td>Avg</td></tr><tr><td>ETE-CNN</td><td>38.12</td><td>30.00</td><td>71.67</td><td>36.67</td><td>70.21</td><td>83.13</td><td>49.38</td><td>70.00</td><td>25.42</td><td>54.79</td><td>52.94</td></tr><tr><td>VLAAI</td><td>46.53</td><td>50.26</td><td>56.72</td><td>60.46</td><td>65.43</td><td>63.56</td><td>62.96</td><td>55.87</td><td>62.38</td><td>60.45</td><td>58.47</td></tr><tr><td>EEGNet</td><td>25.83</td><td>79.17</td><td>75.00</td><td>78.96</td><td>79.37</td><td>81.25</td><td>92.92</td><td>82.92</td><td>95.42</td><td>87.08</td><td>77.79</td></tr><tr><td>DeepConvNet</td><td>41.67</td><td>73.75</td><td>76.46</td><td>82.50</td><td>84.58</td><td>86.88</td><td>90.42</td><td>85.83</td><td>95.63</td><td>87.08</td><td>80.48</td></tr><tr><td>FBCSP+SVM</td><td>38.37</td><td>43.36</td><td>48.31</td><td>50.24</td><td>52.06</td><td>57.91</td><td>57.49</td><td>42.93</td><td>55.83</td><td>51.02</td><td>49.75</td></tr><tr><td>GAT</td><td>43.75</td><td>78.75</td><td>71.04</td><td>79.79</td><td>82.29</td><td>90.42</td><td>89.58</td><td>87.29</td><td>92.08</td><td>90.42</td><td>80.54</td></tr><tr><td>DRDA</td><td>41.15</td><td>79.24</td><td>71.36</td><td>75.32</td><td>82.28</td><td>89.17</td><td>61.93</td><td>84.24</td><td>92.54</td><td>82.48</td><td>75.37</td></tr><tr><td>CATNet</td><td>53.33</td><td>79.58</td><td>82.71</td><td>85.00</td><td>87.08</td><td>91.67</td><td>95.00</td><td>89.17</td><td>94.79</td><td>92.71</td><td>85.10</td></tr></table>

Table 4: Cross-subject classification performance on ten subjects. (Silent Speech Condition).  

<table><tr><td>Method</td><td>S1</td><td>S2</td><td>S3</td><td>S4</td><td>S5</td><td>S6</td><td>S7</td><td>S8</td><td>S9</td><td>S10</td><td>Avg</td></tr><tr><td>CATNetw/odd</td><td>48.96</td><td>80.83</td><td>82.92</td><td>84.17</td><td>87.29</td><td>92.50</td><td>93.54</td><td>89.38</td><td>94.79</td><td>92.50</td><td>84.69</td></tr><tr><td>CATNet</td><td>53.33</td><td>79.58</td><td>82.71</td><td>85.00</td><td>87.08</td><td>91.67</td><td>95.00</td><td>89.17</td><td>94.79</td><td>92.71</td><td>85.10</td></tr></table>

Table 5: Cross-subject ablation results.  

<table><tr><td>Method</td><td>CT</td><td>TF</td><td>FF</td><td>DD</td><td>P</td><td>R</td><td>F1</td></tr><tr><td>\( CATNet_{w/o ct} \)</td><td></td><td>✓</td><td>✓</td><td>✓</td><td>77.63</td><td>77.62</td><td>77.00</td></tr><tr><td>\( CATNet_{w/o BiLSTM} \)</td><td>✓</td><td></td><td>✓</td><td>✓</td><td>78.42</td><td>78.42</td><td>78.41</td></tr><tr><td>\( CATNet_{w/o fusionEMG} \)</td><td></td><td>✓</td><td></td><td>✓</td><td>76.60</td><td>76.60</td><td>76.50</td></tr><tr><td>\( CATNet_{w/o fusionEEG} \)</td><td></td><td>✓</td><td></td><td>✓</td><td>76.46</td><td>76.46</td><td>76.35</td></tr><tr><td>CATNet</td><td>✓</td><td>✓</td><td>✓</td><td>✓</td><td>88.08</td><td>88.08</td><td>88.06</td></tr></table>

Table 6: Ablation studies in 5-fold training scenario. Legend: "CT": Cross-Attention, "TF": Temporal Feature with BiLSTM layer, "FF": Fusing Feature. "w/o." is short for "without".

# Ablation Study

We conducted ablation experiments to assess the contribution of each module in CATNet. The results of 5-fold validation and cross-subject generalization are presented in Tables 5 and 6, respectively. Our analysis focuses on two core aspects of CATNet: (1) the role of cross-attention in multimodal fusion, and (2) the impact of the domain discriminator (DD) on subject-level generalization.

Cross-Attention Mechanism Cross-attention allows the model to selectively focus on the relevant features between EEG and EMG. To assess its importance, we progressively removed the cross-attention module and its sub-components. As shown in Table 6, removing the entire cross-attention module leads to a substantial drop in precision (from  $88.08\%$  to  $77.63\%$ ). Furthermore, when we isolate the effect of each directional attention (i.e., attention from EEG to EMG and vice versa), we observe comparable degradation, with both variants yielding precision scores around  $76 - 77\%$ . These results confirm that cross-attention is indispensable for capturing inter-modal dependencies to boost recognition accuracy.

Generalization Across Subjects To investigate the contribution of the domain discriminator(dd), we compare CAT-

Net with and without the dd module under the cross-subject setting, as presented in Table 5. Overall, the absence of dd leads to a slight drop in average accuracy (from  $85.10\%$  to  $84.69\%$ ), indicating that the model still maintains robust generalization capability even without domain supervision. However, substantial performance gains are observed on individual subjects with the dd module. In particular, for subject S1, accuracy improves significantly from  $48.96\%$  to  $53.33\%$ , highlighting dd's effectiveness in handling severe subject-specific variations. Since our dataset contains a relatively balanced distribution across subjects and employs a minimal-channel configuration that limits overfitting, the marginal domain gaps are already well-handled by the core network. Therefore, dd may yield more substantial benefits in low-resource scenarios or in datasets with greater heterogeneity across subjects or recording conditions.

# Conclusion

In the paper, we propose the CATNet method that utilizes a deliberated mechanism, demonstrating the efficacy of a multimodal EEG-EMG fusion framework for tonal speech decoding, achieving high accuracy in both audible and silent speech conditions with minimal-channel configurations. Notably, CATNet maintains strong generalization ability in cross-subject evaluations—a challenging yet crucial setting for real-world BCI applications. These results establish CATNet as a solid baseline for tone-level bio-signal decoding and highlight its potential for low-resource, multimodal speech interfaces. In future work, we aim to generalize our framework to accommodate additional input modalities beyond EEG and EMG, and apply the framework to broader classification tasks beyond speech decoding. We also aim to validate the generalizability of our architecture across more diverse datasets, further exploring its scalability and potential for real-world deployment in low-resource, multi-modal BCI systems.

# References

Accou, B.; Vanthornhout, J.; hamme, H. V.; and Francart, T. 2023. Decoding of the Speech Envelope from EEG Using the VLAAI Deep Neural Network. *Scientific Reports*, 13: 812.  
Andreou, D.; and Poli, R. 2016. A Feasibility Study of EEG-Based Brain-Computer Interfaces Using Temporal Derivative Features. In Proceedings of the 9th International Joint Conference on Biomedical Engineering Systems and Technologies (BIOSTEC 2016), 210-217.  
Ang, K. K.; Chin, Z. Y.; Zhang, H.; and Guan, C. 2008. Filter Bank Common Spatial Pattern (FBCSP) in Brain-Computer Interface. In 2008 IEEE International Joint Conference on Neural Networks (IEEE World Congress on Computational Intelligence), 2390–2397.  
Barrientos Rojas, S. J.; Ramírez-Valencia, R.; Alonso-Vázquez, D.; Caraza, R.; Martinez, H. R.; Mendoza-Montoya, O.; and Antelis, J. M. 2022. Recognition of grammatical classes of overt speech using electrophysiological signals and machine learning. In 2022 IEEE 4th International Conference on BioInspired Processing (BIP), 1-6.  
Bharali, A.; Borah, B.; Hazarika, U.; and Roy, S. 2024. Enabling the Translation of Electromyographic Signals Into Speech: A Neural Network Based Decoding Approach. SN Computer Science, 5.  
Brumberg, J. S.; Nieto-Castanon, A.; Kennedy, P. R.; and Guenther, F. H. 2010. Brain-computer interfaces for speech communication. Speech communication, 52(4): 367-379.  
Chen, T. Y.-H.; Chen, Y.; Soederhaell, P.; Agrawal, S.; and Shapovalenko, K. 2025. Decoding EEG Speech Perception with Transformers and VAE-based Data Augmentation. arXiv:2501.04359.  
Cortes, C.; and Vapnik, V. 1995. Support-vector networks. Machine Learning, 20(3): 273-297.  
Dash, D.; Ferrari, P.; and Wang, J. 2021. Role of Brainwaves in Neural Speech Decoding. In 2020 28th European Signal Processing Conference (EUSIPCO), 1357-1361.  
Ganin, Y.; Ustinova, E.; Ajakan, H.; Germain, P.; Larochelle, H.; Laviolette, F.; March, M.; and Lempitsky, V. 2016. Domain-Adversarial Training of Neural Networks. Journal of Machine Learning Research, 17(59): 1-35.  
Janke, M.; and Diener, L. 2017. EMG-to-Speech: Direct Generation of Speech From Facial Electromyographic Signals. IEEE/ACM Transactions on Audio, Speech, and Language Processing, 25: 2375-2385.  
Lawhern, V. J.; Solon, A. J.; Waytowich, N. R.; Gordon, S. M.; Hung, C. P.; and Lance, B. J. 2018. EEGNet: a compact convolutional neural network for EEG-based brain-computer interfaces. Journal of neural engineering, 15(5): 056013.  
Lee, Y.-E.; and Lee, S.-H. 2022. EEG-Transformer: Selfattention from Transformer Architecture for Decoding EEG of Imagined Speech. In 2022 10th International Winter Conference on Brain-Computer Interface (BCI), 1-4.  
Li, H.; Wang, M.; Gao, H.; Zhao, S.; Li, G.; and Wang, Y. 2023. Hybrid Silent Speech Interface Through Fusion

of Electroencephalography and Electromyography. In Proceedings of Interspeech 2023, 1184-1188.  
Li, M.; Pun, S. H.; and Chen, F. 2021. Mandarin Tone Classification in Spoken Speech with EEG Signals. In 2021 29th European Signal Processing Conference (EUSIPCO), 1163-1166.  
Lin, T.-Y.; Goyal, P.; Girshick, R.; He, K.; and Dollar, P. 2017. Focal Loss for Dense Object Detection. Proceedings of the IEEE International Conference on Computer Vision, 2980-2988.  
Ni, G.; Xu, Z.; Bai, Y.; Zheng, Q.; Zhao, R.; Wu, Y.; and Ming, D. 2023. EEG-based assessment of temporal fine structure and envelope effect in Mandarin syllable and tone perception. Cerebral Cortex, 33(23): 11287-11299.  
Phinyomark, A.; Quaine, F.; Charbonnier, S.; Serviere, C.; Tarpin-Bernard, F.; and Laurillau, Y. 2013. EMG Feature Evaluation for Improving Myoelectric Pattern Recognition Robustness. Expert Systems with Applications, 40(12): 4832-4840.  
Saha, P.; and Fels, S. 2019. Hierarchical Deep Feature Learning for Decoding Imagined Speech from EEG. In Proceedings of the AAAI Conference on Artificial Intelligence, volume 33, 10019-10020. AAAI Press.  
Schirrmeister, R. T.; Springenberg, J. T.; Fiederer, L. D. J.; Glasstetter, M.; Eggensperger, K.; Tangermann, M.; Hutter, F.; Burgard, W.; and Ball, T. 2017. Deep Learning with Convolutional Neural Networks for EEG Decoding and Visualization. Human Brain Mapping, 38(11): 5391-5420.  
Sharon, R. A.; Narayanan, S. S.; Sur, M.; and Murthy, A. H. 2020. Neural Speech Decoding During Audition, Imagination and Production. IEEE Access, 8: 149714-149729.  
Song, Y.; Zheng, Q.; Wang, Q.; Gao, X.; and Heng, P.-A. 2023. Global Adaptive Transformer for Cross-Subject Enhanced EEG Classification. IEEE Transactions on Neural Systems and Rehabilitation Engineering, 31: 2767-2777.  
Tang, C.; Gao, S.; Li, C.; Yi, W.; Jin, Y.; Zhai, X.; Lei, S.; Meng, H.; Zhang, Z.; Xu, M.; Wang, S.; Chen, X.; Wang, C.; Yang, H.; Wang, N.; Wang, W.; Cao, J.; Feng, X.; Smielewski, P.; Pan, Y.; Song, W.; Birchall, M.; and Occhipinti, L. G. 2025. Wearable intelligent throat enables natural speech in stroke patients with dysarthria. arXiv:2411.18266.  
Vaswani, A.; Shazeer, N.; Parmar, N.; Uszkoreit, J.; Jones, L.; Gomez, A. N.; Kaiser, L. u.; and Polosukhin, I. 2017. Attention is All you Need. In Guyon, I.; Luxburg, U. V.; Bengio, S.; Wallach, H.; Fergus, R.; Vishwanathan, S.; and Garnett, R., eds., Advances in Neural Information Processing Systems, volume 30. Curran Associates, Inc.  
Wang, X.; Li, M.; Li, H.; Pun, S. H.; and Chen, F. 2023a. Cross-Subject Classification of Spoken Mandarin Vowels and Tones with EEG Signals: A Study of End-to-End CNN with Fine-Tuning. In 2023 Asia Pacific Signal and Information Processing Association Annual Summit and Conference (APSIPA ASC), 535-539.  
Wang, X.; Li, M.; Li, H.; Pun, S. H.; and Chen, F. 2023b. Cross-Subject Classification of Spoken Mandarin Vowels and Tones with EEG Signals: A Study of End-to-End CNN

with Fine-Tuning. In 2023 Asia Pacific Signal and Information Processing Association Annual Summit and Conference (APSIPA ASC), 535-539.  
Woo, S.; Park, J.; Lee, J.-Y.; and Kweon, I. S. 2018. CBAM: Convolutional Block Attention Module. In Proceedings of the European Conference on Computer Vision (ECCV).  
World Medical Association. 2013. World Medical Association Declaration of Helsinki: Ethical Principles for Medical Research Involving Human Subjects. JAMA, 310(20): 2191-2194.  
Wu, J.; Zhang, Y.; Xie, L.; Yan, Y.; Zhang, X.; Liu, S.; An, X.; Yin, E.; and Ming, D. 2022. A novel silent speech recognition approach based on parallel inception convolutional neural network and Mel frequency spectral coefficient. Frontiers in Neurorobotics, 16: 971446.  
Zhang, J.; Xu, Q.-T.; Ling, Z.-H.; and Li, H. 2024. Sparsity-Driven EEG Channel Selection for Brain-Assisted Speech Enhancement. arXiv:2311.13436.  
Zhang, Y.; Cai, H.; Wu, J.; Xie, L.; Xu, M.; Ming, D.; Yan, Y.; and Yin, E. 2023. EMG-Based Cross-Subject Silent Speech Recognition Using Conditional Domain Adversarial Network. IEEE Transactions on Cognitive and Developmental Systems, PP: 1-1.  
Zhao, H.; Zheng, Q.; Ma, K.; Li, H.; and Zheng, Y. 2021. Deep Representation-Based Domain Adaptation for Nonstationary EEG Classification. IEEE Transactions on Neural Networks and Learning Systems, 32(2): 535-545.  
Zhu, Y.; Zhuang, F.; and Wang, D. 2019. Aligning domain-specific distribution and classifier for cross-domain classification from multiple sources. In Proceedings of the Thirty-Third AAAI Conference on Artificial Intelligence and Thirty-First Innovative Applications of Artificial Intelligence Conference and Ninth AAAI Symposium on Educational Advances in Artificial Intelligence, AAAI'19/IAAI'19/EAAI'19. AAAI Press. ISBN 978-1-57735-809-1.

# Reproducibility Checklist

# 1. General Paper Structure

1.1. Includes a conceptual outline and/or pseudocode description of AI methods introduced (yes/partial/no/NA) yes  
1.2. Clearly delineates statements that are opinions, hypothesis, and speculation from objective facts and results (yes/no) yes  
1.3. Provides well-marked pedagogical references for less-familiar readers to gain background necessary to replicate the paper (yes/no) yes

# 2. Theoretical Contributions

2.1. Does this paper make theoretical contributions? (yes/no) yes  
If yes, please address the following points:

2.2. All assumptions and restrictions are stated clearly and formally (yes/partial/no) yes  
2.3. All novel claims are stated formally (e.g., in theorem statements) (yes/partial/no) partial  
2.4. Proofs of all novel claims are included (yes/partial/no) partial  
2.5. Proof sketches or intuitions are given for complex and/or novel results (yes/partial/no) yes  
2.6. Appropriate citations to theoretical tools used are given (yes/partial/no) yes  
2.7. All theoretical claims are demonstrated empirically to hold (yes/partial/no/NA) yes  
2.8. All experimental code used to eliminate or disprove claims is included (yes/no/NA) partial

# 3. Dataset Usage

3.1. Does this paper rely on one or more datasets? (yes/no) yes  
If yes, please address the following points:

3.2. A motivation is given for why the experiments are conducted on the selected datasets (yes/partial/no/NA) yes  
3.3. All novel datasets introduced in this paper are included in a data appendix (yes/partial/no/NA) parital  
3.4. All novel datasets introduced in this paper will be made publicly available upon publication of the paper with a license that allows free usage for research purposes (yes/partial/no/NA) no  
3.5. All datasets drawn from the existing literature (potentially including authors' own previously published work) are accompanied by appropriate citations (yes/no/NA) NA  
3.6. All datasets drawn from the existing literature (potentially including authors' own previously published work) are publicly available (yes/partial/no/NA) NA  
3.7. All datasets that are not publicly available are described in detail, with explanation why publicly available alternatives are not scientifically satisfying (yes/partial/no/NA) yes

# 4. Computational Experiments

4.1. Does this paper include computational experiments? (yes/no) yes  
If yes, please address the following points:  
4.2. This paper states the number and range of values tried per (hyper-) parameter during development of

the paper, along with the criterion used for selecting the final parameter setting (yes/partial/no/NA) yes

4.3. Any code required for pre-processing data is included in the appendix (yes/partial/no) partial  
4.4. All source code required for conducting and analyzing the experiments is included in a code appendix (yes/partial/no) yes  
4.5. All source code required for conducting and analyzing the experiments will be made publicly available upon publication of the paper with a license that allows free usage for research purposes (yes/partial/no) yes  
4.6. All source code implementing new methods have comments detailing the implementation, with references to the paper where each step comes from (yes/partial/no) yes  
4.7. If an algorithm depends on randomness, then the method used for setting seeds is described in a way sufficient to allow replication of results (yes/partial/no/NA) yes  
4.8. This paper specifies the computing infrastructure used for running experiments (hardware and software), including GPU/CPU models; amount of memory; operating system; names and versions of relevant software libraries and frameworks (yes/partial/no) partial  
4.9. This paper formally describes evaluation metrics used and explains the motivation for choosing these metrics (yes/partial/no) yes  
4.10. This paper states the number of algorithm runs used to compute each reported result (yes/no) yes  
4.11. Analysis of experiments goes beyond single-dimensional summaries of performance (e.g., average; median) to include measures of variation, confidence, or other distributional information (yes/no) yes  
4.12. The significance of any improvement or decrease in performance is judged using appropriate statistical tests (e.g., Wilcoxon signed-rank) (yes/partial/no) yes  
4.13. This paper lists all final (hyper-)parameters used for each model/algorithm in the paper's experiments (yes/partial/no/NA) yes