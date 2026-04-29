# CRRL: Learning Channel-invariant Neural Representations for High-performance Cross-day Decoding

Anonymous Author(s)

Affiliation

Address

email

# Abstract

Brain-computer interfaces have shown great potential in motor and speech rehabilitation, but still suffer from low performance stability across days, mostly due to the instabilities in neural signals. These instabilities, partially caused by neuron deaths and electrode shifts, leading to channel-level variabilities among different recording days. Previous studies mostly focused on aligning multi-day neural signals of onto a low-dimensional latent manifold to reduce the variabilities, while faced with difficulties when neural signals exhibit significant drift. Here, we propose to learn a channel-level invariant neural representation to address the variabilities in channels across days. It contains a channel-rearrangement module to learn stable representations against electrode shifts, and a channel reconstruction module to handle the missing neurons. The proposed method achieved the state-of-the-art performance with cross-day decoding tasks over two months, on multiple benchmark BCI datasets. The proposed approach showed good generalization ability that can be incorporated to different neural networks.

# 1 Introduction

Brain-computer interfaces (BCIs) have paved a new way for motor and speech rehabilitation Card et al. [2024], Metzger et al. [2023]. However, the long-term stability of BCIs remains a critical problem due to the channel-wise variability of neural signals. BCI systems commonly require frequent recalibration in use, which hinders the user experience Ajiboye et al. [2017].

The channel-wise variability can stem from diverse reasons Degenhart et al. [2020]. First, the appearance of new neurons and the disappearance of existing neurons can happen across different experimental days (Figure 1a). These changes affect the distribution of the channel signal, leading to inconsistencies in the input space used for decoding Flesher et al. [2021], Sussillo et al. [2016]. Second, the movement of neurons or electrodes can also drift in the recorded neural signals at each channel (Figure 1b). The situations that cause channel-wise variability can be highly diverse, such that directly learning a channel-wise invariant neural representation can be a challenging problem.

Existing studies addressed this problem from several aspects. The first group is the data alignment approaches, which aim to align the low-dimensional manifolds of neural signals of different days. Researchers have demonstrated that neural signals contain a consistent low-dimensional neural manifold over long periods of time Gallego et al. [2017]. Study Degenhart et al. [2020] tries to directly align the manifolds' coordinate axes (the neural recording channels). However, it required that a subset of the channels should be stable across different days. Other studies based on domain adaptation (DA) approaches, which regard neural signals from different days as different domains and attempt to align the signals of these domains, including the ADAN Farshchian et al. [2018] and Cycle-GAN Ma et al. [2023] approaches. The second group attempts to improve the robustness

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/2a6d972e-bd7a-4815-bcd5-a7c3603b8148/c5a2dddd379452646b2f68a50b78d8ecbd25ba347b4bab3f9834d79c497577b3.jpg)  
Figure 1: We plot two types of channel-wise variability in neural signals: (a) caused by new or lost neurons. (b) caused by drifted neurons. Our two-module CRRL framework can obtain the channel-invariant representations across days

of cross-day neural decoding by using more data. NDT2 Ye et al. [2024] and POYO Azabou et al. [2024] used a large set of neural data for pretraining to capture the pattern of variation between sessions. These large-scale methods implicitly account for differences in neurons or channels, but require higher training costs. The key challenge is to achieve long-term stable BCI at low cost.

Inspired by variability patterns of the neural signal, we propose a Channel Rearrangement and Reconstruction Learning framework (CRRL). It contains two main modules: 1) a channel rearrangement module to deal with situations such as new coming neurons explicitly and drifts in neural signals, and a channel reconstruction module to handle situations such as missing neurons. We found that the two operations can highly enhance the channel-level consistency across different days, facilitating a channel-invariant neural representation and improving the neural decoding performance.

We evaluate the proposed method on both simulation datasets with diverse channel-wise variabilities and multiple neural signal datasets with motor, handwriting and speech decoding tasks. With the neural decoding tasks, we evaluate the neural decoding performance of our approach with long-term neural signals with time spans over two months. Experimental results demonstrate that our approach achieves stable decoding performance compared with existing studies, especially for a long period. Moreover, our approach can be incorporated with other methods as a plug-in module, to enhance the neural recording performance and robustness across days.

# 2 Method

The factors causing channel-wise variability can be summarized into two categories: 1) new or lost neurons, and 2) drifted neurons. CRRL uses two modules to handle these two cases separately.

Specifically, in the rearrangement module, we use the permutation matrix obtained by our permutation network to rearrange the signals of day k, and the training objective is to maximize the similarity between each channel on day k and day 0. In the reconstruction module, we employ a channel-based Vector Quantized Variational Autoencoder (VQ-VAE) Van Den Oord et al. [2017] with randomly masked signals of day 0 to achieve the reconstruction of channel signals and frequency domain features. During the evaluation, we used the data of day  $\mathrm{k + n}$  as input and obtained the output sequentially through the rearrangement and reconstruction network. Then, we use the output signal to perform downstream decoding tasks, where the decoder is trained by the signals of day 0.

# 2.1 Rearrangement: Channel Permutation Network

Below, we first formulate the tasks of channel permutation and describe the structure of our permutation network. Next, we describe the process of the Sinkhorn-Knopp algorithm Mena et al. [2018] to obtain differentiable approximations of permutation matrices. Finally, we introduce our loss function for our rearrangement training.

# 2.1.1 Problem Formulation

Given neural signal data from  $k$  days  $\mathcal{D} = \{\mathbf{X}_0,\mathbf{X}_1,\dots ,\mathbf{X}_{k - 1}\}$ , where  $\mathbf{X}_d\in \mathbb{R}^{N\times C\times T}$  represents the data from day  $d$ , with  $N$  samples,  $C$  channels, and  $T$  time points, our goal is to find permutation matrices  $\{\mathbf{M}_1,\ldots ,\mathbf{M}_{k - 1}\}$  that rearrange each day's channels with those of day 0. The rearranged

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/2a6d972e-bd7a-4815-bcd5-a7c3603b8148/8bf86bd480f10f0a6dd602a85c58e6df897e9a5513bd635b1b7f51cb57916aad.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/2a6d972e-bd7a-4815-bcd5-a7c3603b8148/bf67d590a10f4d38947e818f2b197ebaaa07e10bc7a7f927320cc86a219a207f.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/2a6d972e-bd7a-4815-bcd5-a7c3603b8148/43c1ba71bc8a10c99edb3aca4a158e3c3dcd3a1e305b420d654a13d11ff58282.jpg)  
Figure 2: The framework of CRRL. Top: we plot our two-stage training process. Bottom: we plot the network structure of our permutation network and channel encoder. Right: we plot the evaluation process of CRRL, which needs a well-trained permutation network and channel-based VQ-VAE.

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/2a6d972e-bd7a-4815-bcd5-a7c3603b8148/3a67331d7f6b7a5567261bc75bc78aa7dc1cda6df6c184636c55bdc5595b5ab1.jpg)

73 data is given by:

$$
\mathbf {X} _ {d} ^ {\prime} = \mathbf {M} _ {d} ^ {\top} \mathbf {X} _ {d}, \quad \text {f o r} d = 1, \dots , k - 1. \tag {1}
$$

# 2.1.2 Predicting Permutation Matrices by Neural Network

To parameterize the permutation matrices in a differentiable manner, we employ a multi-layer perceptron (MLP)  $f_{\theta}$  with shared parameters  $\theta$  across all days. For each day  $d$ , we flatten the data along the channel and time dimensions to form the input to the MLP:

$$
\mathbf {x} _ {d} ^ {\text {f l a t}} = \operatorname {F l a t t e n} \left(\mathbf {X} _ {d}\right) \in \mathbb {R} ^ {N \times (C \times T)}. \tag {2}
$$

The MLP processes the flattened input to produce logits representing the unnormalized log probabilities for the permutation matrix  $\mathbf{L}_d$ :

$$
\mathbf {L} _ {d} = f _ {\theta} \left(\mathbf {x} _ {d} ^ {\text {f l a t}}\right), \quad \mathbf {L} _ {d} \in \mathbb {R} ^ {N \times C \times C}. \tag {3}
$$

# 2.1.3 Sinkhorn Algorithm for Doubly Stochastic Approximation

Permutation matrices are special cases of doubly stochastic matrices with binary entries. To obtain differentiable approximations of permutation matrices while enabling gradient-based optimization, we adopt the Sinkhorn-Knopp algorithm with a continuous relaxation strategy Mena et al. [2018]. This relaxation allows the model to learn permutation patterns in a probabilistic manner during training, while recovering exact permutations via discretization at inference.

Continuous Relaxation via Gumbel-Sinkhorn To bridge the gap between discrete permutations and continuous optimization, we introduce a Gumbel noise perturbation into the logits  $\mathbf{L}_d$ , following the Gumbel-Sinkhorn framework Jang et al. [2017a]. The perturbed logits are defined as:

$$
\tilde {\mathbf {L}} _ {d} = \mathbf {L} _ {d} + \gamma \epsilon , \quad \epsilon \sim \operatorname {G u m b e l} (0, 1), \tag {4}
$$

where  $\gamma > 0$  controls the noise intensity. This perturbation encourages exploration during training while maintaining differentiability. And the proof about this differentiability is detailed in Appendix.

The doubly stochastic matrix  $\mathbf{M}_d$  is then computed by applying the Sinkhorn operator  $\mathcal{S}$  to the perturbed logits:

$$
\mathbf {M} _ {d} = \mathcal {S} \left(\frac {\tilde {\mathbf {L}} _ {d}}{\tau}\right), \tag {5}
$$

where  $\tau > 0$  is a temperature parameter. Lower  $\tau$  sharpens the output distribution towards a permutation matrix, whereas higher  $\tau$  results in a softer distribution.

Sinkhorn Operator with Iterative Normalization The Sinkhorn operator  $\mathcal{S}$  iteratively normalizes the input matrix to satisfy row and column stochasticity constraints. Starting from the exponentiated logits:

$$
\mathbf {K} _ {d} ^ {(0)} = \exp \left(\frac {\tilde {\mathbf {L}} _ {d}}{\tau}\right), \tag {6}
$$

we perform alternating row and column normalizations for  $T_{\mathrm{sink}}$  iterations:

$\mathbf{K}_d^{(t)} = \mathbf{K}_d^{(t - 1)}\oslash \left(\mathbf{K}_d^{(t - 1)}\mathbf{1}_C\right)$  (Row norm),  $\mathbf{K}_d^{(t)} = \mathbf{K}_d^{(t)}\oslash \left(\mathbf{1}_C^\top \mathbf{K}_d^{(t)}\right)$  (Column norm), (7)

where  $\varnothing$  denotes element-wise division, and  $\mathbf{1}_C$  is a vector of ones. After  $T_{\mathrm{sink}}$  iterations, we obtain  $\mathbf{M}_d = \mathbf{K}_d^{(T_{\mathrm{sink}})}$ .

Discretization via Hungarian Algorithm at Inference During training,  $\mathbf{M}_d$  remains a continuous doubly stochastic matrix to preserve differentiability. At inference, we convert  $\mathbf{M}_d$  to an exact permutation matrix  $\mathbf{P}_d$  using the Hungarian algorithm Kuhn [1955]:

# 2.1.4 Loss Functions For Rearrangement Training

To train the MLP to produce permutation matrices that effectively align the channels, we define a loss function comprising the negative Pearson correlation loss and an entropy regularization term. Compared to MSE, the negative Pearson correlation loss focuses more on the shape and trend of the signals rather than their absolute amplitudes.

Negative Pearson Correlation Loss For each task  $t \in \{1, \dots, T\}$  and channel  $c \in \{1, \dots, C\}$ , we compute the average signal over all samples from day 0 belonging to task  $t$ :

$$
\bar {\mathbf {x}} _ {0, t, c} = \frac {1}{N _ {0 , t}} \sum_ {n \in \mathcal {I} _ {0, t}} \mathbf {x} _ {0, n, c}, \tag {8}
$$

where  $N_{0,t}$  is the number of samples from day 0 belonging to task  $t$ ,  $\mathcal{I}_{0,t}$  is the index set of these samples,  $\mathbf{x}_{0,n,c}$  is the signal for sample  $n$  and channel  $c$  from day 0 data.

Then, the negative Pearson correlation loss is defined as:

$$
\mathcal {L} _ {\text {c o r r}, d} = - \frac {1}{N C} \sum_ {n, c} \frac {\left\langle \mathbf {x} _ {d , n , c} ^ {\prime} - \overline {{\mathbf {x}}} _ {d , n , c} ^ {\prime} , \bar {\mathbf {x}} _ {0 , y _ {n} , c} - \bar {\overline {{\mathbf {x}}}} _ {0 , y _ {n} , c} \right\rangle}{\left\| \mathbf {x} _ {d , n , c} ^ {\prime} - \bar {\mathbf {x}} _ {d , n , c} ^ {\prime} \right\| _ {2} \left\| \bar {\mathbf {x}} _ {0 , y _ {n} , c} - \bar {\overline {{\mathbf {x}}}} _ {0 , y _ {n} , c} \right\| _ {2}}, \tag {9}
$$

where  $\mathbf{x}_{d,n,c}^{\prime}$  is the signal for sample  $n$  and channel  $c$  from reordered day  $d$  data,  $y_{n}$  is the task label of sample  $n$ ,  $\bar{\mathbf{x}}_{0,y_n,c}$  is the average signal over all day 0 samples belonging to task  $y_{n}$  and channel  $c$ ,  $\overline{\mathbf{x}}_{d,n,c}^{\prime}$  and  $\overline{\mathbf{x}}_{0,y_n,c}$  are the mean over time of  $\mathbf{x}_{d,n,c}^{\prime}$  and  $\bar{\mathbf{x}}_{0,y_n,c}$ , respectively.

The total correlation loss is then:

$$
\mathcal {L} _ {\text {c o r r}} = \sum_ {d = 1} ^ {k - 1} \mathcal {L} _ {\text {c o r r}, d}. \tag {10}
$$

Entropy Regularization To encourage the approximation matrices  $\mathbf{M}_d$  to be close to true permutation matrices, we add an entropy regularization term:

$$
\mathcal {L} _ {\text {e n t r o p y}, d} = - \frac {1}{N} \sum_ {n} ^ {N} \sum_ {i} ^ {C} \sum_ {j} ^ {C} M _ {d, n, i, j} \log M _ {d, n, i, j}. \tag {11}
$$

The total entropy regularization loss is:

$$
\mathcal {L} _ {\text {e n t r o p y}} = \sum_ {d = 1} ^ {k - 1} \mathcal {L} _ {\text {e n t r o p y}, d}. \tag {12}
$$

Total Loss for Stage One The overall loss function for stage one is:

$$
\mathcal {L} _ {\text {s t a g e 1}} = \mathcal {L} _ {\text {c o r r}} + \lambda_ {\text {e n t r o p y}} \mathcal {L} _ {\text {e n t r o p y}}. \tag {13}
$$

The two components of the loss function guarantee that the rearranged signal on day  $k$  closely resembles that of day 0 while also optimizing the approximation of the permutation matrix. After training, the parameters of the permutation network are fixed for the subsequent training or evaluation phase.

# 2.2 Reconstruction: Channel-based VQ-VAE

Firstly, we formulate the tasks of channel reconstruction. Then, we describe the architecture of our channel-based VQ-VAE. VQ-VAE discretizes the continuous latent space using vector quantization, creating a discrete codebook which is suitable for data with discrete characteristics, such as spike signals. Discrete encoding enhances robustness to input noise and effectively handles random disturbances in spike signals. Next, we introduce the loss function of our reconstruction training.

# 2.2.1 Problem Formulation

Given neural signal data from day 0 and the rearranged data from day  $k$ , which are mixed together as  $X_{mix}$  in a ratio of 7:3. Our goal is to reconstruct missing or corrupted segments in the neural signals. During training, we simulate such conditions by randomly masking a signal segment from one of the channels in each sample. Specifically, for each sample  $n$ , we randomly select a channel  $c_n$  and a time interval  $[ti_{\mathrm{start}}, ti_{\mathrm{end}}]$ , and set:

$$
\tilde {\mathbf {x}} _ {m i x, n, c _ {n}} \left[ t i _ {\text {s t a r t}}: t i _ {\text {e n d}} \right] = 0, \tag {14}
$$

where  $\tilde{\mathbf{x}}_{mix,n,c_n}$  is the masked signal for sample  $n$  and channel  $c_{n}$ .

# 2.2.2 VQ-VAE Architecture

The architecture of the VQ-VAE is illustrated in Figure 2. It consists of an encoder that independently embeds the raw time series from different channels as tokens, a cross-channel attention module that captures inter-channel dependencies, and a decoder comprising an MLP network that reconstructs the signals. The VQ-VAE also includes a vector quantization layer for discretizing the latent representations.

Channel Encoder The encoder  $E_{\phi}$  processes the masked signals to produce latent representations.

For each sample  $n$ , channel  $c$  and time  $T_i$ , the raw signal  $\tilde{\mathbf{x}}_{mix,n,c} \in \mathbb{R}^{T_i}$  is embedded using a fully connected layer to produce a token representation:

$$
\mathbf {e} _ {n, c} = \operatorname {E m b e d} \left(\tilde {\mathbf {x}} _ {m i x, n, c}\right) = \mathbf {W} _ {e} \tilde {\mathbf {x}} _ {m i x, n, c} + \mathbf {b} _ {e} \in \mathbb {R} ^ {d _ {e}}, \tag {15}
$$

where  $\mathbf{W}_e\in \mathbb{R}^{d_e\times T}$  and  $\mathbf{b}_e\in \mathbb{R}^{d_e}$  are learnable parameters, and  $d_{e}$  is the embedding dimension.

The embeddings from all channels are input into a cross-channel attention mechanism to capture dependencies among channels. We stack the embeddings for each sample to form  $\mathbf{E}_n = [\mathbf{e}_{n,1};\mathbf{e}_{n,2};\dots;\mathbf{e}_{n,C}]\in \mathbb{R}^{C\times d_e}$ .

We apply a self-attention mechanism Vaswani [2017]:

$$
\mathbf {H} _ {n} = \operatorname {M u l t i H e a d A t t e n t i o n} \left(\mathbf {E} _ {n}\right), \tag {16}
$$

where  $\mathbf{H}_n\in \mathbb{R}^{C\times d_e}$  contains the attention representations for each channel.

Each attention representation  $\mathbf{h}_{n,c} \in \mathbb{R}^{d_e}$  is passed through a feed-forward network to obtain the latent representation:

$$
\mathbf {z} _ {n, c} = \operatorname {R e L U} \left(\mathbf {h} _ {n, c} \mathbf {W} _ {1} + \mathbf {b} _ {1}\right) \mathbf {W} _ {2} + \mathbf {b} _ {2} \in \mathbb {R} ^ {d}, \tag {17}
$$

where  $\mathbf{W}_1\in \mathbb{R}^{d_e\times d_{\mathrm{ff}}}$ $\mathbf{W}_2\in \mathbb{R}^{d_{\mathrm{ff}}\times d}$  , and  $\mathbf{b}_1$  ,  $\mathbf{b}_2$  are biases.

Vector Quantization Layer We use a codebook  $\mathcal{C} = \{\mathbf{e}_k\}_{k=1}^K$ , where each codeword  $\mathbf{e}_k \in \mathbb{R}^d$ . Each latent vector  $\mathbf{z}_{n,c}$  is quantized by finding the nearest codeword:

$$
\mathbf {q} _ {n, c} = \mathbf {e} _ {k ^ {*}}, \quad \text {w h e r e} k ^ {*} = \arg \min  _ {k} \| \mathbf {z} _ {n, c} - \mathbf {e} _ {k} \| _ {2} ^ {2}. \tag {18}
$$

MLP Decoder The decoder  $D_{\psi}$  reconstructs the signals from the quantized embeddings. It consists of a feed-forward network:

$$
\hat {\mathbf {x}} _ {n, c} = \mathbf {W} _ {d} \mathbf {q} _ {n, c} + \mathbf {b} _ {d} \in \mathbb {R} ^ {T}, \tag {19}
$$

where  $\mathbf{W}_d\in \mathbb{R}^{T\times d}$  and  $\mathbf{b}_d\in \mathbb{R}^T$  are learnable parameters.

# 2.2.3 Loss Function For Reconstruction Training

We train the VQ-VAE by minimizing a loss function, including reconstruction and commitment losses. We reconstruct signals in both the time domain and the frequency domain simultaneously to improve the stability of the reconstruction.

Time Domain Reconstruction Loss We compute the mean squared error (MSE) between the reconstructed signals and the original signals for the masked entries  $m_{n,c}$ :

$$
\mathcal {L} _ {\text {t i m e}} = \frac {1}{\sum_ {n , c} m _ {n , c}} \sum_ {n, c} m _ {n, c} \| \hat {\mathbf {x}} _ {n, c} - \mathbf {x} _ {n, c} \| _ {2} ^ {2}. \tag {20}
$$

Frequency Domain Reconstruction Loss We also compute the MSE in the frequency domain features (amplitude  $\mathcal{A}(\cdot)$  and phase  $\phi (\cdot)$  via Discrete Fourier Transform (DFT)):

$$
\mathcal {L} _ {\mathcal {A}} = \frac {1}{\sum m _ {n , c}} \sum_ {n, c} m _ {n, c} \| \mathcal {A} (\hat {\mathbf {x}} _ {n, c}) - \mathcal {A} (\mathbf {x} _ {n, c}) \| _ {2} ^ {2} \tag {21}
$$

$$
\mathcal {L} _ {\phi} = \frac {1}{\sum m _ {n , c}} \sum_ {n, c} m _ {n, c} \| \phi (\hat {\mathbf {x}} _ {n, c}) - \phi (\mathbf {x} _ {n, c}) \| _ {2} ^ {2} \tag {22}
$$

$$
\mathcal {L} _ {\text {f r e q}} = \mathcal {L} _ {\mathcal {A}} + \mathcal {L} _ {\phi} \tag {23}
$$

Vector Quantization Commitment Loss The commitment loss encourages the encoder outputs to be close to the codewords:

$$
\mathcal {L} _ {\mathrm {v q}} = \frac {1}{N C} \sum_ {n, c} \| \operatorname {s g} [ \mathbf {z} _ {n, c} ] - \mathbf {q} _ {n, c} \| _ {2} ^ {2} + \beta \| \mathbf {z} _ {n, c} - \operatorname {s g} [ \mathbf {q} _ {n, c} ] \| _ {2} ^ {2}, \tag {24}
$$

where  $\mathrm{sg}[\cdot ]$  denotes the stop-gradient operator, and  $\beta$  is the commitment cost weight.

Total Loss The total loss function is:

$$
\mathcal {L} _ {\text {s t a g e 2}} = \mathcal {L} _ {\text {t i m e}} + \lambda_ {\text {f r e q}} \mathcal {L} _ {\text {f r e q}} + \lambda_ {\text {v q}} \mathcal {L} _ {\text {v q}}, \tag {25}
$$

where  $\lambda_{\mathrm{freq}}$  and  $\lambda_{\mathrm{vq}}$  are hyperparameters.

Figure 2 illustrates the conceptual CRRL training and evaluation processes. Algorithms 1 and 2 specify the two stages of CRRL training in detail. In the rearrangement training, the first step is to predict the permutation matrices. Then, CRRL rearranges the spike channels and obtains the rearranged spike. In the reconstruction training, we predict the masked signal and its frequency feature. During optimization, our approach learns to robustly restore the information of the day 0 signal. For evaluation, we can obtain the reconstructed data by well-trained CRRL. The obtained data can decode downstream tasks by a decoder trained on day 0.

# 3 Experiments

# 3.1 Setup

We evaluate our method for experiments on simulation and real neural datasets. For the simulation dataset, we simulate two channel-wise variability in the simulation dataset: 1) new or lost neurons and 2) drifted neurons. For 1), we delete/add part of the input channels. For 2), we randomly shuffle the input channels. Additionally, we set different change ratios (5% or 10%) to compare the impact of different ratios on performance. To simulate the plasticity of neurons, we also replace part of the neurons with some reserved neurons that have different tuning curves. For real datasets, we use two human datasets and five monkey datasets. The human datasets include a handwriting dataset Willett et al. [2021] and a speech dataset Willett et al. [2023]. And the monkey datasets Dyer et al. [2017] comprise two Center-out task datasets ((C) and (M)), two isometric wrist task datasets ((J) and (S)), and a key grasping task dataset (G).

To evaluate and compare the performance of models in different periods, we divided all the datasets into five different time intervals according to the number of days from day 0. The dataset and split details are described in Appendix A.

Baseline Methods. We compared our method with five cross-day decoding methods used in BCI. 1) A manifold-based method Stabilizedbci Degenhart et al. [2020]; 2) Another manifold-based method NoMAD Karpowicz et al. [2022]; 3) A domain adaptation method SD-Net Fang et al. [2023]; 4) An adversarial domain adaptation method ADAN Farshchian et al. [2018]; 5) Another adversarial domain adaptation method Cycle-GAN Ma et al. [2023]. The detailed hyper-parameter settings of these methods are described in Appendix B.

We used SVM to perform classification tasks for decoding in downstream tasks and Wiener Filter Chen et al. [2006] to perform regression tasks.

Table 1: Ablation study on simulation dataset.  

<table><tr><td>R2/acc</td><td>w/o RA</td><td>w/o RC</td><td>RA + RC</td></tr><tr><td>New/lost neuron (5 %)</td><td>0.83/99.1</td><td>0.72/92.7</td><td>0.92/99.5</td></tr><tr><td>New/lost neuron (10 %)</td><td>0.81/96.1</td><td>0.69/89.3</td><td>0.87/99.3</td></tr><tr><td>Shuffled channel (5 %)</td><td>0.15/55.1</td><td>0.85/92.1</td><td>0.89/98.0</td></tr><tr><td>Shuffled channel (10 %)</td><td>0.05/48.3</td><td>0.77/87.5</td><td>0.86/98.2</td></tr><tr><td>Changed function (5 %)</td><td>0.66/80.8</td><td>0.45/64.7</td><td>0.73/91.4</td></tr></table>

# 3.2 Results on Simulation Dataset

We evaluate CRRL under three simulated neural instabilities (Table 1). We ablate either the Rearrangement Module (RA) or Reconstruction Module (RC) to analyze module contributions. Here, we use Coefficient of Determination  $(R^2)$  and accuracy (acc) to evaluate the performance of regression and classification on the simulation dataset, respectively.

Table 1 reported that using two modules together gives the best performance in all scenarios. For the scenario of new/lost neurons, without RC (w/o RC) degrades performance significantly (0.92/99.5% to 0.72/92.7%), indicating RC's critical role in compensating for neuron loss. For the scenario of drifted neurons, w/o RA gives the worst performance, and w/o RC achieves the second-best performance, suggesting RA is vital for handling neuron drifting. When tuning function changes, RA+RC achieves 91.4% accuracy with a 26.7% relative improvement over the w/o RC. RC contributes more to  $R^2$  and acc (0.66/80.8% compared to 0.45/64.7%), implying it effectively adapts to latent representational shifts.

# 3.3 Results on Speech and Handwriting Decoding

We compare our method with SD-Net and NoMAD on speech and handwriting datasets. The decoding target of the speech dataset is 7 words with a "do nothing" condition, where we use acc as the evaluation metric. Similarly, the decoding target of the handwriting dataset is 31 characters, and we also use acc as the metric.

Figure 3 shows CRRL's improvements in cross-day decoding performance with SD-Net and NoMAD. For the speech dataset, CRRL shows consistent performance on different days. Notably, CRRL achieves accuracy recovery to  $86\%$  on day 21 while accuracies of SD-Net and NoMAD decline to  $62\%$  and  $42\%$  respectively. Moreover, the performance advantage of CRRL is more obvious when the time span is longer.

Table 2: The performance of regression and classification prediction which compares with different cross-day decoding methods.  

<table><tr><td rowspan="2">R2/acc</td><td rowspan="2">Model</td><td rowspan="2">Task</td><td colspan="6">Number of days since day 0</td></tr><tr><td>0</td><td>[5, 10)</td><td>[10, 20)</td><td>[20, 40)</td><td>[40, 65)</td><td>[65, +∞)</td></tr><tr><td rowspan="4">Center-Out (C)</td><td>Stabilizedbci</td><td rowspan="4">Trajectory/Direction</td><td rowspan="4">0.84/86.5</td><td>0.59/56.6</td><td>0.52/50.7</td><td>0.45/44.8</td><td>-/-</td><td>-/-</td></tr><tr><td>SD-Net</td><td>0.73/69.3</td><td>0.65/62.5</td><td>0.62/63.3</td><td>-/-</td><td>-/-</td></tr><tr><td>NoMAD</td><td>0.55/48.4</td><td>0.58/50.6</td><td>0.41/37.9</td><td>-/-</td><td>-/-</td></tr><tr><td>CRRL (Ours)</td><td>0.75/77.1</td><td>0.68/70.5</td><td>0.65/66.8</td><td>-/-</td><td>-/-</td></tr><tr><td rowspan="4">Center-Out (M)</td><td>Stabilizedbci</td><td rowspan="4">Trajectory/Direction</td><td rowspan="4">0.68/73.1</td><td>-/-</td><td>0.38/51.6</td><td>0.34/43.7</td><td>-/-</td><td>-/-</td></tr><tr><td>SD-Net</td><td>-/-</td><td>0.45/62.0</td><td>0.39/52.0</td><td>-/-</td><td>-/-</td></tr><tr><td>NoMAD</td><td>-/-</td><td>0.33/39.5</td><td>0.26/29.7</td><td>-/-</td><td>-/-</td></tr><tr><td>CRRL (Ours)</td><td>-/-</td><td>0.51/63.5</td><td>0.45/57.4</td><td>-/-</td><td>-/-</td></tr><tr><td rowspan="4">ISO (J)</td><td>Stabilizedbci</td><td rowspan="4">Trajectory/Direction</td><td rowspan="4">0.73/92.5</td><td>0.38/57.4</td><td>0.32/53.1</td><td>0.23/35.0</td><td>0.20/36.5</td><td>0.17/29.1</td></tr><tr><td>SD-Net</td><td>0.42/65.2</td><td>0.35/58.6</td><td>0.28/44.2</td><td>0.25/43.8</td><td>0.20/34.5</td></tr><tr><td>NoMAD</td><td>0.44/65.2</td><td>0.4562.4</td><td>0.37/40.8</td><td>0.28/37.5</td><td>0.31/39.7</td></tr><tr><td>CRRL (Ours)</td><td>0.51/66.3</td><td>0.48/61.5</td><td>0.43/62.2</td><td>0.46/48.6</td><td>0.47/51.1</td></tr><tr><td rowspan="4">ISO (S)</td><td>Stabilizedbci</td><td rowspan="4">Trajectory/Direction</td><td rowspan="4">0.75/94.4</td><td>0.33/43.3</td><td>0.35/47.2</td><td>0.24/40.9</td><td>0.18/25.0</td><td>&lt;0 /14.8</td></tr><tr><td>SD-Net</td><td>0.40/56.5</td><td>0.37/53.7</td><td>0.36/53.7</td><td>0.32/45.6</td><td>0.24/35.9</td></tr><tr><td>NoMAD</td><td>0.34/53.3</td><td>0.40/51.2</td><td>0.38/45.0</td><td>0.37/44.1</td><td>0.29/31.3</td></tr><tr><td>CRRL (Ours)</td><td>0.43/57.2</td><td>0.39/56.6</td><td>0.35/54.5</td><td>0.37/54.1</td><td>0.30/45.2</td></tr><tr><td rowspan="3">ISO (J)</td><td>ADAN</td><td rowspan="3">EMG</td><td rowspan="3">0.71</td><td>0.66</td><td>0.60</td><td>0.56</td><td>0.54</td><td>0.48</td></tr><tr><td>Cycle-GAN</td><td>0.68</td><td>0.65</td><td>0.63</td><td>0.59</td><td>0.50</td></tr><tr><td>CRRL (Ours)</td><td>0.70</td><td>0.66</td><td>0.69</td><td>0.65</td><td>0.61</td></tr><tr><td rowspan="3">Key (G)</td><td>ADAN</td><td rowspan="3">EMG</td><td rowspan="3">0.46</td><td>0.26</td><td>0.21</td><td>0.18</td><td>&lt;0</td><td>-</td></tr><tr><td>Cycle-GAN</td><td>0.27</td><td>0.25</td><td>0.20</td><td>0.09</td><td>-</td></tr><tr><td>CRRL (Ours)</td><td>0.41</td><td>0.37</td><td>0.35</td><td>0.32</td><td>-</td></tr></table>

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/2a6d972e-bd7a-4815-bcd5-a7c3603b8148/e951fc25e98e8e9ab3fc6dafe7df2b2b7da1ccdf938844213445ca652195655a.jpg)  
CRRL SD-Net NoMAD

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/2a6d972e-bd7a-4815-bcd5-a7c3603b8148/9d691db2840ecc1beb8a09b334ed4682bcd6bebda1d5ad5078e32a6e42284082.jpg)  
Handwriting Dataset  
Speech Dataset  
CRRL SD-Net NoMAD

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/2a6d972e-bd7a-4815-bcd5-a7c3603b8148/b974b47b584c5f5b4fa8e9ca5c7eff296c668afa4c117ce48a5a4dba3faa8c0a.jpg)  
Test on day 0  
Figure 3: (Left) we compare our CRRL with two baseline methods (SD-Net and NoMAD) on speech and handwriting datasets. We evaluate the performance using the classifier trained on day 0 data. (Right) we use CRRL to decode the hand trajectory across days. First, we use the regressor trained with the data from day 0 to evaluate the performance. In the middle figure, this regressor completely loses its decoding ability on day k data. However, through CRRL, the regressor recovers its performance, which is close to the performance on day 0 data.

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/2a6d972e-bd7a-4815-bcd5-a7c3603b8148/3e3f9baf3ceca2924b2da678aeb387f4b069ab6629274058b1e1ecbf26016df9.jpg)  
Decoder trained on day 0  
Test on day k (w/o CRRL)

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/2a6d972e-bd7a-4815-bcd5-a7c3603b8148/95a498eaa4be81b197e1b801ae8d2bcaba4046d1ead9b37df180938cfe33bfb9.jpg)  
Test on day k (CRRL)

For the handwriting dataset, Our CRRL framework maintains superior long-term performance, outperforming existing methods significantly. CRRL shows stability with  $67\%$  accuracy at Day 16 (vs SD-Net's  $57\%$  and NoMAD's  $32\%$ ).

# 3.4 Results on Motor Decoding

We compare CRRL with Stabilizedbci, SD-Net, and NoMAD on five monkey neural datasets, which include diverse motor decoding tasks. For hand trajectory and electromyography (EMG) decoding, we use  $R^2$  as an evaluation metric. For the eight-direction classification, we use accuracy as a metric.

Table 2 shows that CRRL achieves consistent superiority in both trajectory regression  $(R^2)$  and direction classification (acc) tasks, particularly under challenging long-term decoding scenarios. For the Center-Out datasets (C and M), CRRL maintains stable performance as days progress. On the Center-Out (C), CRRL achieves  $R^2$ /acc of  $0.75 / 77.1\%$  for days [5, 10], surpassing SD-Net  $(0.73 / 69.3\%)$  and Stabilizedbci  $(0.59 / 56.6\%)$ . Notably, even after 20–40 days, CRRL retains  $0.65 / 66.8$ , exhibiting only a  $12.8\%$  drop in  $R^2$  compared to SD-Net's  $15.1\%$  decline. On the ISO (J) dataset, CRRL achieves  $0.47 / 51.1\%$ $R^2$ /acc at  $[65, +\infty)$  days, outperforming NoMAD  $(0.31 / 39.7\%)$  and SD-Net  $(0.20 / 34.5\%)$ . For the challenging Key (G) dataset, CRRL maintains  $0.35$ $R^2$  at [20, 40] days, a  $94\%$  improvement over Cycle-GAN (0.20).

Table 3: Ablation Study on Real Neural Datasets.  

<table><tr><td rowspan="2"></td><td colspan="2">Component</td><td colspan="3">Center-Out (C)</td><td colspan="3">ISO (J)</td><td colspan="3">Key (G)</td></tr><tr><td>RA</td><td>RC</td><td>[5, 10)</td><td>[10, 20)</td><td>[20, 40)</td><td>[5, 10)</td><td>[10, 20)</td><td>[20, 40)</td><td>[5, 10)</td><td>[10, 20)</td><td>[20, 40)</td></tr><tr><td>CRRL</td><td>✓</td><td>-</td><td>0.73/68.1</td><td>0.61/64.6</td><td>0.57/63.5</td><td>0.44/57.7</td><td>0.41/48.3</td><td>0.41/52.5</td><td>0.35</td><td>0.31</td><td>0.32</td></tr><tr><td>CRRL</td><td>-</td><td>✓</td><td>0.73/66.4</td><td>0.64/57.6</td><td>0.52/53.2</td><td>0.47/62.2</td><td>0.36/53.0</td><td>0.32/49.3</td><td>0.38</td><td>0.33</td><td>0.26</td></tr><tr><td>CRRL</td><td>✓</td><td>✓</td><td>0.75/77.1</td><td>0.68/70.5</td><td>0.65/66.8</td><td>0.51/66.3</td><td>0.48/61.5</td><td>0.43/62.2</td><td>0.41</td><td>0.37</td><td>0.35</td></tr></table>

Table 4: Comparison with large-scale models including POYO-1 and NDT2 Multi. PT is the pretrain model and FSS is the few shot setting,  

<table><tr><td>Method</td><td>Monkey C</td><td>M1-A</td><td>M2</td></tr><tr><td>POYO-1 + Full finetune</td><td>0.9683 ± 0.01</td><td>-</td><td>-</td></tr><tr><td>NDT2 Multi + FSS</td><td>-</td><td>0.59 ± 0.07</td><td>0.43 ± 0.08</td></tr><tr><td>CRRL w/o PT</td><td>0.8715 ± 0.03</td><td>0.42 ± 0.13</td><td>0.31 ± 0.07</td></tr><tr><td>CRRL PT + Full finetune</td><td>0.9750 ± 0.02</td><td>0.63 ± 0.08</td><td>0.55 ± 0.13</td></tr></table>

Table 5: Plugin-in experiment.  

<table><tr><td>R2</td><td>Day 7</td><td>Day 30</td><td>Day 56</td></tr><tr><td>ADAN</td><td>0.26 ± 0.04</td><td>0.18 ± 0.05</td><td>&lt;0</td></tr><tr><td>Cycle-GAN</td><td>0.27 ± 0.02</td><td>0.20 ± 0.03</td><td>0.09 ± 0.02</td></tr><tr><td>RA + ADAN</td><td>0.29 ± 0.02</td><td>0.23 ± 0.03</td><td>0.14 ± 0.03</td></tr><tr><td>RA + Cycle-GAN</td><td>0.33 ± 0.01</td><td>0.27 ± 0.01</td><td>0.20 ± 0.02</td></tr></table>

# 3.5 Ablation Study

We conduct ablation study experiments on Center-Out (C), ISO (J) and Key (G) datasets to investigate the effectiveness of two modules of CRRL (shown in Table 3). The decoding target of ISO (J) is hand trajectory. On the Center-Out (C) dataset,  $\mathrm{RA} + \mathrm{RC}$  achieves  $0.75R^2$  in [5,10) days, which is  $2.7\%$  higher than RA-alone (0.73) and RC-alone (0.73). This advantage of performance grew over time, delivering  $12.3\%$  accuracy improvement ( $66.8\%$  vs  $63.5\% / 53.2\%$ ) at [20,40) days. Results on the ISO (J) dataset demonstrate that  $\mathrm{RA} + \mathrm{RC}$  achieves classification accuracy of  $62.2\%$  at [20,40) days, outperforming individual components by  $18.7\%$  (RC) and  $18.4\%$  (RA). Notably, RC proves particularly crucial for Key (G) EMG decoding, where RA achieves 0.38 accuracy at [5,10) days vs RA's 0.35. However,  $\mathrm{RA} + \mathrm{RC}$  yields  $7.9\%$  additional gain (0.41).

# 3.6 Comparison with Large-Scale Models

The goal of our method is to achieve long-term stable BCI decoding using a small amount of data for training. As shown in Table 4, CRRL w/o PT, which only uses 5 days of data for training, achieves a performance close to large-scale methods such as POYO-1Azabou et al. [2024] and NDT2 MultiYe et al. [2024]. For a fully consistent comparison, we perform large-scale pretraining using more training data which is consistent with these large-scale methods and achieves a better performance.

# 3.7 Combining CRRL Module into DA Methods

Since our RC module can be regarded as a special domain adaptation method, and RA is a pre-alignment before adaptation, it can be incorporated with the existing DA method as a plug-in. We evaluate the performance of plug-ins on the Key (G) dataset. As demonstrated in Table 5. When combined with Cycle-GAN, the RA module boosts  $R^2$  scores by  $22.2\%$  on Day 7 (0.33 vs 0.27 baseline) and maintains  $122\%$  higher accuracy by Day 56 (0.20 vs 0.09). Similar improvements are shown in ADAN. Notably, the RA+Cycle-GAN achieves better performance separation over time:  $6.7\%$  advantage on Day 7 expands to  $11.1\%$  by Day 30 and  $11.0\%$  on Day 56. These results suggest CRRL's effectiveness design enables plug-and-play enhancement of DA methods.

# 4 Conclusion

In this work, we propose CRRL, a Channel Rearrangement and Reconstruction Learning framework. Our model is inspired by the channel-wise variability in neural signals. By adapting different types of variability in the model, it effectively alleviates the damage of this variability on the decoder and achieves state-of-the-art performance on multiple tasks. CRRL has good robustness, which makes its advantage more obvious when the time span is long. In addition, CRRL can also be combined with other methods as plug-ins to improve the performance of other methods.

However, although our work achieves better performance than the existing methods, we still observe a slow decline in performance over time, which may be due to slow changes in neuronal population modulation caused by learning or environmental changes. How to accurately capture the modulation change patterns of neuronal populations is another interesting direction for future work. Overall, we hope the proposed cross-day decoding framework will inspire new intelligence paradigms and provide a tool for long-term stable clinical BCIs.

# References

A Bolu Ajiboye, Francis R Willett, Daniel R Young, William D Memberg, Brian A Murphy, Jonathan P Miller, Benjamin L Walter, Jennifer A Sweet, Harry A Hoyen, Michael W Keith, et al. Restoration of reaching and grasping movements through brain-controlled muscle stimulation in a person with tetraplegia: a proof-of-concept demonstration. The Lancet, 389(10081): 1821-1830, 2017.  
Mehdi Azabou, Vinam Arora, Venkataramana Ganesh, Xineng Mao, Santosh Nachimuthu, Michael Mendelson, Blake Richards, Matthew Perich, Guillaume Lajoie, and Eva Dyer. A unified, scalable framework for neural population decoding. Advances in Neural Information Processing Systems, 36, 2024.  
Nicholas S Card, Maitreyee Wairragkar, Carrina Iacobacci, Xianda Hou, Tyler Singer-Clark, Francis R Willett, Erin M Kunz, Chaofei Fan, Maryam Vahdati Nia, Darrel R Deo, et al. An accurate and rapidly calibrating speech neuroprosthesis. New England Journal of Medicine, 391(7):609-618, 2024.  
Jingdong Chen, Jacob Benesty, Yiteng Huang, and Simon Doclo. New insights into the noise reduction wiener filter. IEEE Transactions on audio, speech, and language processing, 14(4): 1218-1234, 2006.  
Marco Cuturi. Sinkhorn distances: Lightspeed computation of optimal transport. NeurIPS, 2013.  
Alan D Degenhart, William E Bishop, Emily R Oby, Elizabeth C Tyler-Kabara, Steven M Chase, Aaron P Batista, and Byron M Yu. Stabilization of a brain-computer interface via the alignment of low-dimensional spaces of neural activity. Nature biomedical engineering, 4(7):672-685, 2020.  
Eva L Dyer, Mohammad Gheshlaghi Azar, Matthew G Perich, Hugo L Fernandes, Stephanie Naufel, Lee E Miller, and Konrad P Kording. A cryptography-based approach for movement decoding. Nature biomedical engineering, 1(12):967-976, 2017.  
Tao Fang, Qian Zheng, Yu Qi, and Gang Pan. Extracting semantic-dynamic features for long-term stable brain computer interface. In Proceedings of the AAAI Conference on Artificial Intelligence, volume 37, pages 5965-5973, 2023.  
Ali Farshchian, Juan A Gallego, Joseph P Cohen, Yoshua Bengio, Lee E Miller, and Sara A Solla. Adversarial domain adaptation for stable brain-machine interfaces. arXiv preprint arXiv:1810.00045, 2018.  
Sharlene N Flesher, John E Downey, Jeffrey M Weiss, Christopher L Hughes, Angelica J Herrera, Elizabeth C Tyler-Kabara, Michael L Boninger, Jennifer L Collinger, and Robert A Gaunt. A brain-computer interface that evokes tactile sensations improves robotic arm control. Science, 372 (6544):831-836, 2021.  
Juan A Gallego, Matthew G Perich, Lee E Miller, and Sara A Solla. Neural manifolds for the control of movement. Neuron, 94(5):978-984, 2017.  
Vikash Gilja, Paul Nuyujukian, Cindy A Chestek, John P Cunningham, Byron M Yu, Joline M Fan, Mark M Churchland, Matthew T Kaufman, Jonathan C Kao, Stephen I Ryu, et al. A high-performance neural prosthesis enabled by control algorithm design. Nature neuroscience, 15(12): 1752-1757, 2012.  
Eric Jang, Shixiang Gu, and Ben Poole. Categorical reparameterization with gumbel-softmax. *ICLR*, 2017a.  
Eric Jang, Shixiang Gu, and Ben Poole. Categorical reparameterization with gumbel-softmax. International Conference on Learning Representations, 2017b.  
Brianna M Karpowicz, Yahia H Ali, Lahiru N Wimalasena, Andrew R Sedler, Mohammad Reza Keshtkaran, Kevin Bodkin, Xuan Ma, Lee E Miller, and Chethan Pandarinath. Stabilizing brain-computer interfaces through alignment of latent dynamics. BioRxiv, pages 2022-04, 2022.

Harold W Kuhn. The hungarian method for the assignment problem. Naval Research Logistics Quarterly, 1955.  
Xuan Ma, Fabio Rizzoglio, Kevin L Bodkin, Eric Perreault, Lee E Miller, and Ann Kennedy. Using adversarial networks to extend brain computer interface decoding accuracy over time. *elife*, 12: e84296, 2023.  
Gonzalo Mena, David Belanger, Scott Linderman, and Jasper Snoek. Learning latent permutations with gumbel-sinkhorn networks. arXiv preprint arXiv:1802.08665, 2018.  
Sean L Metzger, Kaylo T Littlejohn, Alexander B Silva, David A Moses, Margaret P Seaton, Ran Wang, Maximilian E Dougherty, Jessie R Liu, Peter Wu, Michael A Berger, et al. A high-performance neuroprosthesis for speech decoding and avatar control. Nature, 620(7976): 1037-1046, 2023.  
David Sussillo, Sergey D Stavisky, Jonathan C Kao, Stephen I Ryu, and Krishna V Shenoy. Making brain-machine interfaces robust to future neural variability. Nature communications, 7(1):13749, 2016.  
Aaron Van Den Oord, Oriol Vinyals, et al. Neural discrete representation learning. Advances in neural information processing systems, 30, 2017.  
A Vaswani. Attention is all you need. Advances in Neural Information Processing Systems, 2017.  
Francis R Willett, Donald T Avansino, Leigh R Hochberg, Jaimie M Henderson, and Krishna V Shenoy. High-performance brain-to-text communication via handwriting. Nature, 593(7858): 249-254, 2021.  
Francis R Willett, Erin M Kunz, Chaofei Fan, Donald T Avansino, Guy H Wilson, Eun Young Choi, Foram Kamdar, Matthew F Glasser, Leigh R Hochberg, Shaul Druckmann, et al. A high-performance speech neuroprosthesis. Nature, 620(7976):1031-1036, 2023.  
Joel Ye, Jennifer Collinger, Leila Wehbe, and Robert Gaunt. Neural data transformer 2: multi-context pretraining for neural spiking activity. Advances in Neural Information Processing Systems, 36, 2024.

# A Experiments Details

# A.1 Simulation Dataset Details

We conducted the simulation dataset based on the cosine tuning curve model Gilja et al. [2012]: The tuning function links motor cortex signals to hand movement direction. This biological tuning can be simulated using a cosine function:

$$
f _ {i} (t) = a _ {i, 0} + a _ {i, x} \cos \theta_ {t} + a _ {i, y} \sin \theta_ {t} + \epsilon_ {i}, \tag {26}
$$

where  $f$  denotes the estimated firing rates,  $a_{i,0}$ ,  $a_{i,x}$ ,  $a_{i,y}$  are the coefficients including baseline,  $\cos PD_i$  and  $\sin PD_i$  respectively, PD means the preferred direction, the  $\epsilon$  means the noise term and  $\theta_t$  means the moving direction at time  $t$ .

# A.2 Real Dataset Details

In Section 3, we have described the datasets used in the experiments Dyer et al. [2017], Willett et al. [2023, 2021]. Here, we give their details and download links:

- Isometric wrist (ISO). In the Isometric wrist datasets, Monkeys J and S performed an isometric wrist task, controlling a cursor by applying forces on a padded box. Each trial began with a center target hold (0.2–1.0 s), followed by a randomly selected outer target and an auditory cue. EMG data were collected from 7 muscles in Monkey J's left arm (ECU, FCU, ECRl, EDC, FCR, FDP, ECRb) and 8 muscles in Monkey S's left arm and hand (FDP1, FDP2, FCR, 1DI, FPB, EDC, MD, ECRl). Trial lengths varied as no temporal alignment was performed.  
- Center-out reach. In the Center-Out datasets, Monkeys C and M performed a center-out reaching task using a planar manipulandum, moving the handle in a parasagittal plane. Each trial began with the monkey moving to the center of the workspace, followed by a random waiting period before one of eight outer targets appeared. Trials were extracted from the 'gocue time' to the 'trial end', as the monkeys remained stationary before the gocue.  
- Key Grasping. In Key Grasping dataset, Monkey G performed a grasping task, reaching and grasping a small rectangular cuboid under the screen using a key grasp with the thumb and index finger. Each trial began with the monkey resting its hand on a touchpad for a random period (0.5–1.0 s). Trials were extracted from the 'gocue time' to the 'trial end', as movements were random before the gocue. EMG data were collected from 8 muscles in the left arm and hand (FCR, FDP, PT, FPB, 1DI, SUP, ECU, EDC).  
- **Handwriting.** In the handwritten dataset, the neural activity was recorded from two microelectrode arrays which including 192 channels in the motor area. In the experiments of handwriting dataset, the participant attempted to write 31 different characters in response to cues shown on a computer screen. The cue list includes the following characters: 'a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j', 'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's', 't', 'u', 'v', 'w', 'x', 'y', 'z', 'greaterThan', 'comma', 'apostrophe', 'tilde', 'questionMark'.  
- Speech. In the speech dataset, the neural activity was recorded from four microelectrode arrays (each array includes 64 channels and we only use the first two arrays here). In the experiments of speech dataset, the participant attempted to speak 7 single words (and a "do nothing" condition) in response to cues shown on a computer. The cue list includes the following words: 'choice', 'day', 'kite', 'though', 'veto', and 'were'.

More parameters of these datasets are shown in Table 6.

# A.3 Dataset Split

To investigate the decoder's performance changes over different time periods, we divide all the datasets into five time periods: [5, 10), [10, 20), [20, 40), [40, 65),  $[65, +\infty)$ . The data before day

Table 6: Detailed dataset parameters.  

<table><tr><td>Dataset</td><td>Range of days</td><td>Num of recordings</td><td>Day 0</td><td>Decoding target</td><td>Decoding Task</td></tr><tr><td>ISO (J)</td><td>95</td><td>20</td><td>20150730</td><td>EMGs, hand trajectory and 8 directions</td><td>Regression &amp; Classification</td></tr><tr><td>ISO (S)</td><td>83</td><td>18</td><td>20120821</td><td>EMGs, hand trajectory and 8 directions</td><td>Regression &amp; Classification</td></tr><tr><td>Center-Out (C)</td><td>38</td><td>12</td><td>20160927</td><td>Hand trajectory and 8 directions</td><td>Regression &amp; Classification</td></tr><tr><td>Center-Out (M)</td><td>32</td><td>11</td><td>20140203</td><td>Hand trajectory and 8 directions</td><td>Regression &amp; Classification</td></tr><tr><td>Key (G)</td><td>53</td><td>8</td><td>20190812</td><td>EMGs</td><td>Regression</td></tr><tr><td>Handwriting</td><td>51</td><td>10</td><td>20191125</td><td>31 characters</td><td>Classification</td></tr><tr><td>Speech</td><td>41</td><td>9</td><td>20220616</td><td>7 words and a &quot;do nothing&quot; condition</td><td>Classification</td></tr></table>

421 5 includes day 0 as training data (Figure 4). In particular, in the handwriting and Center-Out (M) datasets, there is no data before day 5, and we take the training set to the first day after day 0. For each time period, we compute the average of all data performance in the time period. We will average performance across 10 random seeds for each data point.

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/2a6d972e-bd7a-4815-bcd5-a7c3603b8148/a9710dcd02847ab790fa3f7df3e2b212724f66eff8d5ec5d9f0b2d03133794dc.jpg)  
Figure 4: We show the selection of training data for different datasets (black rectangle). Data from day 0-5 were selected as training data for most of the datasets. We divide the different time phases with blue dashed lines, which correspond to the time phases of Table 2.

# A.4 Metric Details

We adopt the Accuracy (ACC) metric to evaluate classification tasks (8 directions, phonemes and characters), which measures the proportion of correctly predicted samples. For regression tasks (hand trajectory), we use the Coefficient of Determination  $(\mathbf{R}^2)$  to assess the proportion of variance in the target variable explained by the model. In multivariate regression tasks (EMGs), we extend  $\mathbf{R}^2$  to Multi-Target  $\mathbf{R}^2$  to evaluate the model's performance across multiple output variables simultaneously. These metrics are calculated as follows:

Accuracy (ACC):

$$
\mathrm {A C C} = \frac {1}{n} \sum_ {i = 1} ^ {n} \mathbb {I} \left(y _ {i} = \hat {y} _ {i}\right) \tag {27}
$$

where  $y_{i}$  represents the true label,  $\hat{y}_i$  represents the predicted label,  $\mathbb{I}(\cdot)$  is the indicator function, and  $n$  is the total number of samples.

Coefficient of Determination  $(\mathbf{R}^2)$ :

$$
\mathrm {R} ^ {2} = 1 - \frac {\sum_ {i = 1} ^ {n} \left(y _ {i} - \hat {y} _ {i}\right) ^ {2}}{\sum_ {i = 1} ^ {n} \left(y _ {i} - \bar {y}\right) ^ {2}} \tag {28}
$$

where  $y_{i}$  represents the actual value,  $\hat{y}_i$  represents the predicted value, and  $\bar{y}$  is the mean of the actual values.

Multi-Variate  $\mathbf{R}^2$ :

$$
\text {M u l t i - V a r i a t e} \mathbf {R} ^ {2} = 1 - \frac {\sum_ {j = 1} ^ {m} \sum_ {i = 1} ^ {n} \left(y _ {i , j} - \hat {y} _ {i , j}\right) ^ {2}}{\sum_ {j = 1} ^ {m} \sum_ {i = 1} ^ {n} \left(y _ {i , j} - \bar {y} _ {j}\right) ^ {2}} \tag {29}
$$

where  $y_{i,j}$  represents the actual value of the  $j$ -th target for the  $i$ -th sample,  $\hat{y}_{i,j}$  represents the predicted value of the  $j$ -th target for the  $i$ -th sample,  $\bar{y}_j$  is the mean of the actual values for the  $j$ -th target,  $m$  is the number of targets, and  $n$  is the number of samples.

These metrics collectively offer a comprehensive evaluation of model performance across diverse tasks.

# B Additional Experiments

The results of main experiment with error intervals are as follow:

Table 7: The performance of regression and classification prediction which compares with different cross-day decoding methods.  

<table><tr><td rowspan="2">R2/acc</td><td rowspan="2">Model</td><td rowspan="2">Task</td><td colspan="6">Number of days since day 0</td></tr><tr><td>0</td><td>[5, 10)</td><td>[10, 20)</td><td>[20, 40)</td><td>[40, 65)</td><td>[65, +∞)</td></tr><tr><td rowspan="4">Center-Out (C)</td><td>Stabilizedbci</td><td rowspan="4">Direction</td><td rowspan="4">86.5± 0.011</td><td>56.6± 0.027</td><td>50.7± 0.157</td><td>44.8± 0.110</td><td>-/-</td><td>-/-</td></tr><tr><td>SD-Net</td><td>69.3± 0.152</td><td>62.5± 0.005</td><td>63.3± 0.232</td><td>-/-</td><td>-/-</td></tr><tr><td>NoMAD</td><td>48.4± 0.023</td><td>50.6± 0.157</td><td>37.9± 0.226</td><td>-/-</td><td>-/-</td></tr><tr><td>CRRL (Ours)</td><td>77.1± 0.117</td><td>70.5± 0.198</td><td>66.8± 0.117</td><td>-/-</td><td>-/-</td></tr><tr><td rowspan="4">Center-Out (M)</td><td>Stabilizedbci</td><td rowspan="4">Direction</td><td rowspan="4">73.1± 0.208</td><td>-</td><td>51.6± 0.181</td><td>43.7± 0.052</td><td>-</td><td>-</td></tr><tr><td>SD-Net</td><td>-</td><td>62.0± 0.151</td><td>52.0± 0.149</td><td>-</td><td>-</td></tr><tr><td>NoMAD</td><td>-</td><td>39.5± 0.233</td><td>29.7± 0.140</td><td>-</td><td>-</td></tr><tr><td>CRRL (Ours)</td><td>-</td><td>63.5± 0.126</td><td>57.4± 0.048</td><td>-</td><td>-</td></tr><tr><td rowspan="4">ISO (J)</td><td>Stabilizedbci</td><td rowspan="4">Direction</td><td rowspan="4">92.5± 0.240</td><td>57.4± 0.089</td><td>53.1± 0.205</td><td>35.0± 0.120</td><td>36.5± 0.105</td><td>29.1± 0.015</td></tr><tr><td>SD-Net</td><td>65.2± 0.228</td><td>58.6± 0.159</td><td>44.2± 0.061</td><td>43.8± 0.181</td><td>34.5± 0.032</td></tr><tr><td>NoMAD</td><td>65.2± 0.175</td><td>62.4± 0.023</td><td>40.8± 0.111</td><td>37.5± 0.203</td><td>39.7± 0.119</td></tr><tr><td>CRRL (Ours)</td><td>66.3± 0.160</td><td>61.5± 0.204</td><td>62.2± 0.107</td><td>48.6± 0.180</td><td>51.1± 0.008</td></tr><tr><td rowspan="4">ISO (S)</td><td>Stabilizedbci</td><td rowspan="4">Direction</td><td rowspan="4">94.4± 0.072</td><td>43.3± 0.023</td><td>47.2± 0.229</td><td>40.9± 0.172</td><td>25.0± 0.247</td><td>14.8± 0.176</td></tr><tr><td>SD-Net</td><td>56.5± 0.024</td><td>53.7± 0.009</td><td>53.7± 0.060</td><td>45.6± 0.048</td><td>35.9± 0.214</td></tr><tr><td>NoMAD</td><td>53.3± 0.065</td><td>51.2± 0.188</td><td>45.0± 0.127</td><td>44.1± 0.187</td><td>31.3± 0.135</td></tr><tr><td>CRRL (Ours)</td><td>57.2± 0.160</td><td>56.6± 0.077</td><td>54.5± 0.237</td><td>54.1± 0.199</td><td>45.2± 0.210</td></tr><tr><td rowspan="3">ISO (J)</td><td>ADAN</td><td rowspan="3">EMG</td><td rowspan="3">0.71± 0.060</td><td>0.66± 0.152</td><td>0.60± 0.100</td><td>0.56± 0.110</td><td>0.54± 0.106</td><td>0.48± 0.057</td></tr><tr><td>Cycle-GAN</td><td>0.68± 0.212</td><td>0.65± 0.074</td><td>0.63± 0.114</td><td>0.59± 0.183</td><td>0.50± 0.036</td></tr><tr><td>CRRL (Ours)</td><td>0.70± 0.234</td><td>0.66± 0.123</td><td>0.69± 0.223</td><td>0.65± 0.239</td><td>0.61± 0.070</td></tr><tr><td rowspan="3">Key (G)</td><td>ADAN</td><td rowspan="3">EMG</td><td rowspan="3">0.46± 0.117</td><td>0.26± 0.091</td><td>0.21± 0.019</td><td>0.18± 0.145</td><td>&lt;0</td><td>-</td></tr><tr><td>Cycle-GAN</td><td>0.27± 0.112</td><td>0.25± 0.152</td><td>0.20± 0.146</td><td>0.09± 0.234</td><td>-</td></tr><tr><td>CRRL (Ours)</td><td>0.41± 0.193</td><td>0.37± 0.043</td><td>0.35± 0.205</td><td>0.32± 0.101</td><td>-</td></tr><tr><td rowspan="4">Center-Out (C)</td><td>Stabilizedbci</td><td rowspan="4">Trajectory</td><td rowspan="4">0.84± 0.186</td><td>0.59± 0.246</td><td>0.52± 0.163</td><td>0.45± 0.189</td><td>-</td><td>-</td></tr><tr><td>SD-Net</td><td>0.73± 0.239</td><td>0.65± 0.070</td><td>0.62± 0.176</td><td>-</td><td>-</td></tr><tr><td>NoMAD</td><td>0.55± 0.123</td><td>0.58± 0.234</td><td>0.41± 0.223</td><td>-</td><td>-</td></tr><tr><td>CRRL (Ours)</td><td>0.75± 0.114</td><td>0.68± 0.009</td><td>0.65± 0.106</td><td>-</td><td>-</td></tr><tr><td rowspan="4">Center-Out (M)</td><td>Stabilizedbci</td><td rowspan="4">Trajectory</td><td rowspan="4">0.68± 0.077</td><td>-</td><td>0.38± 0.199</td><td>0.34± 0.210</td><td>-</td><td>-</td></tr><tr><td>SD-Net</td><td>-</td><td>0.45± 0.060</td><td>0.39± 0.236</td><td>-</td><td>-</td></tr><tr><td>NoMAD</td><td>-</td><td>0.33± 0.036</td><td>0.26± 0.183</td><td>-</td><td>-</td></tr><tr><td>CRRL (Ours)</td><td>-</td><td>0.51± 0.212</td><td>0.45± 0.057</td><td>-</td><td>-</td></tr><tr><td rowspan="4">ISO (J)</td><td>Stabilizedbci</td><td rowspan="4">Trajectory</td><td rowspan="4">0.73± 0.070</td><td>0.38± 0.239</td><td>0.32± 0.223</td><td>0.23± 0.204</td><td>0.20± 0.117</td><td>0.17± 0.183</td></tr><tr><td>SD-Net</td><td>0.42± 0.228</td><td>0.35± 0.032</td><td>0.28± 0.159</td><td>0.25± 0.157</td><td>0.20± 0.117</td></tr><tr><td>NoMAD</td><td>0.44± 0.163</td><td>0.45± 0.176</td><td>0.37± 0.160</td><td>0.28± 0.127</td><td>0.31± 0.187</td></tr><tr><td>CRRL (Ours)</td><td>0.51± 0.246</td><td>0.48± 0.186</td><td>0.43± 0.205</td><td>0.46± 0.043</td><td>0.47± 0.101</td></tr><tr><td rowspan="4">ISO (S)</td><td>Stabilizedbci</td><td rowspan="4">Trajectory</td><td rowspan="4">0.75± 0.193</td><td>0.33± 0.146</td><td>0.35± 0.152</td><td>0.24± 0.112</td><td>0.18± 0.237</td><td>&lt;0</td></tr><tr><td>SD-Net</td><td>0.40± 0.145</td><td>0.37± 0.019</td><td>0.36± 0.091</td><td>0.32± 0.117</td><td>0.24± 0.234</td></tr><tr><td>NoMAD</td><td>0.34± 0.069</td><td>0.40± 0.061</td><td>0.38± 0.136</td><td>0.37± 0.095</td><td>0.29± 0.242</td></tr><tr><td>CRRL (Ours)</td><td>0.43± 0.134</td><td>0.39± 0.221</td><td>0.35± 0.187</td><td>0.37± 0.108</td><td>0.30± 0.186</td></tr></table>

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/2a6d972e-bd7a-4815-bcd5-a7c3603b8148/433d713e01b3abaa946ecb7f09032c6b6c3b30c9ae5e2102e40b100333d44e75.jpg)  
Figure 5: Comparison on different parameter setting. (a) placeholder.(b) placeholder.(c) placeholder.

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/2a6d972e-bd7a-4815-bcd5-a7c3603b8148/7cab0e4c8b1402eaecc17a64ffbf329c1a0e8d95b6a9ed8c2ad54d9be8ac91cf.jpg)

# B.1 Analysis of Parameter Sensitivity

We compare the parameter sensitivity of our method with Cycle-GAN and ADAN. In the experiment, we selected a recording in the ISO (J) dataset (Day 30), and the decoding target was EMG. We compare the performance of the models with different batch sizes (BS) and learning rates (LR),

respectively. Here LR is only set to the LR of the decoder. When comparing one of the parameters, the other parameter is fixed, as shown in the bottom left of Figure 5. Results show that ADAN can fluctuate greatly and even degrade the performance significantly under different parameter Settings. However, our CRRL and Cycle-GAN are more stable. In contrast, our method performs better than Cycle-GAN in all settings.

# B.2 Additional Ablation Study

# B.2.1 Higher Change Ratios

The results of ablation study on simulation dataset show that when the change ratios increase, the performance of the static decoder will rapidly worsen. However, the performance of CRRL will decline slowly.

Table 8: Ablation study on simulation dataset with higher change ratios.  

<table><tr><td>R2/acc</td><td>w/o RA</td><td>w/o RC</td><td>RA + RC</td></tr><tr><td>New/lost neuron (5 %)</td><td>0.83/99.1</td><td>0.72/92.7</td><td>0.92/99.5</td></tr><tr><td>New/lost neuron (10 %)</td><td>0.81/96.1</td><td>0.69/89.3</td><td>0.87/99.3</td></tr><tr><td>New/lost neuron (15 %)</td><td>0.65/84.2</td><td>0.69/89.3</td><td>0.63/79.5</td></tr><tr><td>New/lost neuron (30 %)</td><td>0.43/56.9</td><td>0.48/51.9</td><td>0.87/99.3</td></tr><tr><td>Shuffled channel (5 %)</td><td>0.15/55.1</td><td>0.85/92.1</td><td>0.89/98.0</td></tr><tr><td>Shuffled channel (10 %)</td><td>0.05/48.3</td><td>0.77/87.5</td><td>0.86/98.2</td></tr><tr><td>Shuffled channel (15 %)</td><td>&lt;0/25.7</td><td>0.52/61.3</td><td>0.67/81.8</td></tr><tr><td>Changed function (5 %)</td><td>0.66/80.8</td><td>0.45/64.7</td><td>0.73/91.4</td></tr><tr><td>Changed function (10 %)</td><td>0.32/56.2</td><td>0.27/44.2</td><td>0.55/75.0</td></tr><tr><td>Changed function (15 %)</td><td>&lt;0/37.0</td><td>&lt;0/28.6</td><td>0.33/48.4</td></tr></table>

# B.2.2 Loss of Rearrangement Learning

Our RA module is designed to learn a permutation matrix that aligns the channels of the re-ordered day k data as closely as possible to those of the day 0 data. Intuitively, using MSE as the loss function like a reasonable choice. However, compared to MSE, the negative Pearson correlation loss focuses more on the shape and trend of the signals rather than their absolute amplitudes, which is particularly important for processing time-series data like neural signals. In our experiments, we observed that using negative Pearson correlation loss not only converges more easily but also delivers better performance than MSE.

Table 9: Albation Study on Key (G) dataset. NPC means the negative Pearson correlation loss. Replaced means that replace with other channels from a different session.  

<table><tr><td>R2</td><td>Day 7</td><td>Day 30</td><td>Day 56</td></tr><tr><td>CRRL &amp; MSE</td><td>0.26±0.050</td><td>0.18±0.079</td><td>0.16 ± 0.088</td></tr><tr><td>CRRL &amp; NPC</td><td>0.41±0.093</td><td>0.35±0.007</td><td>0.32±0.091</td></tr><tr><td>CRRL &amp; VAE</td><td>0.26±0.105</td><td>0.21±0.126</td><td>0.22±0.148</td></tr><tr><td>CRRL &amp; MLP</td><td>0.36±0.019</td><td>0.33±0.052</td><td>0.28±0.091</td></tr><tr><td>CRRL &amp; VQ-VAE</td><td>0.41±0.093</td><td>0.35±0.007</td><td>0.32±0.091</td></tr><tr><td>CRRL wo Replaced</td><td>0.41±0.093</td><td>0.35±0.007</td><td>0.32±0.091</td></tr><tr><td>CRRL wi Replaced</td><td>0.42±0.025</td><td>0.35±0.091</td><td>0.32±0.056</td></tr></table>

# B.2.3 Backbone of Reconstruction Module

VQ-VAE discretizes the continuous latent space through vector quantization, forming a discrete codebook. This makes it more advantageous when dealing with data with discrete characteristics (such as spike signals). Specifically, discrete encoding is more robust to input noise and is suitable for handling random disturbances in spike signals. Each vector in the codebook represents a potential pattern, which helps to separate the activation patterns or behavioral states of different channels. Recently, researchers have attempted to use VQ-VAE for encoding on various different signals and have achieved great performance. To further demonstrate the superiority of VQ-VAE in our task, we have conducted a minor experiment to replace VQ-VAE with the original VAE or MLP.

# B.3 The Number of Parameters and Computation Time

The two-module design of CRRL results in extra parameters and computation time compared with regular cross-day methods. However, it still outperforms large-scale pre-training methods.

Table 10: Number of model parameters and iter speed.  

<table><tr><td>Method</td><td>#Param.</td><td>Iterations per second</td></tr><tr><td>POYO-1</td><td>50.51 MB</td><td>31.91it/s</td></tr><tr><td>NDT2</td><td>72.88 MB</td><td>11.20it/s</td></tr><tr><td>SD-Net</td><td>11.43 MB</td><td>42.46it/s</td></tr><tr><td>ADAN</td><td>9.48 MB</td><td>26.72it/s</td></tr><tr><td>Cycle-GAN</td><td>18.79 MB</td><td>21.49it/s</td></tr><tr><td>CRRL</td><td>26.46 MB</td><td>18.25it/s</td></tr></table>

# C Hyperparameters Settings

# C.1 Our CRRL

Table 11: Hyperparameters for rearrangement training.  

<table><tr><td>Hyperparameters</td><td>Values</td></tr><tr><td>Batch Size</td><td>128</td></tr><tr><td>Initial Temperature τinitial</td><td>1</td></tr><tr><td>Shuffling Rate</td><td>0.1</td></tr><tr><td>Final Temperature τfinal</td><td>0.001</td></tr><tr><td>Decay Rate γ</td><td>0.01</td></tr><tr><td>Entropy Coefficient λentropy</td><td>0.2</td></tr><tr><td>Number of Training Epochs</td><td>300</td></tr><tr><td>Learning Rate</td><td>0.001</td></tr></table>

Table 12: Hyperparameters for reconstruction training.  

<table><tr><td>Hyperparameters</td><td>Values</td></tr><tr><td>Batch Size</td><td>256</td></tr><tr><td>Masking Ratio</td><td>0.05</td></tr><tr><td>Embedding Size of Encoder</td><td>128</td></tr><tr><td>Num of Attention Head</td><td>4</td></tr><tr><td>Codebook Size</td><td>1024, 64</td></tr><tr><td>Commitment Cost Weight β</td><td>0.25</td></tr><tr><td>λfreq</td><td>0.1</td></tr><tr><td>λvq</td><td>0.2</td></tr><tr><td>Number of Training Epochs</td><td>500</td></tr><tr><td>Learning Rate</td><td>0.001</td></tr></table>

We undertake several practical considerations to ensure adequate training and inference in our implementation. We adopt the Adam optimizer with a learning rate of 0.001 for model training and utilize a batch size of 32 samples. The hyperparameters, such as the weights of different loss  $\lambda_{\mathrm{freq}}$  and  $\lambda_{\mathrm{vq}}$  are chosen based on validation performance. During masked channel modeling, a masking ratio of 0.05 determines the proportion of channels to mask in each input, and a random channel shuffling rate of 0.1 is applied during the training of the permutation network to enhance robustness.

The embedding size of encoder  $E_{\theta}$  is 128, and the number of attention heads is 4. The codebook size  $K$  is 512, and the commitment cost weight  $\beta$  is set to 0.25 to balance expressiveness and computational efficiency. Our model is implemented using PyTorch, enabling flexible model design and training, and training and inference are performed on GPUs to accelerate computation, with specific experiments conducted on NVIDIA Tesla A100 GPUs.

# C.2 Stabilizedbci

Stabilizedbci Degenhart et al. [2020] aims to stabilize brain-computer interfaces (BCIs) by leveraging the concept of a "neural manifold," a low-dimensional representation of population-level neural activity. The proposed approach addresses the challenge of neural recording instabilities, such as electrode shifts or neuron dropout, which can disrupt BCI performance. By aligning the neural manifold across different time points using stable electrodes as reference points, the method maintains a consistent mapping of neural activity to movement intent. This eliminates the need for frequent recalibration, allowing the BCI to provide reliable performance even under severe recording instabilities, and it does so without requiring knowledge of the user's intent.

Table 13: Hyperparameters for Stabilizedbci training.  

<table><tr><td>Hyperparameters</td><td>Values</td></tr><tr><td>Dim of Latent</td><td>10</td></tr><tr><td>Num of FA models</td><td>5</td></tr><tr><td>Maximum Num of EM iterations</td><td>100000</td></tr><tr><td>EM stopping criteria</td><td>0.00001</td></tr><tr><td>Minimum private variance threshold</td><td>0.1</td></tr><tr><td>Num of rows of loading matrix</td><td>90</td></tr><tr><td>Alignment L2 norm threshold</td><td>0.01</td></tr></table>

# C.3 SD-Net

SD-Net Fang et al. [2023] focuses on extracting both semantic and dynamic features from neural signals, leveraging the idea that low-dimensional dynamics can represent high-dimensional neural activity. By embedding these features into a unified space, the method enables recalibration without requiring labeled data from new sessions. Additionally, the paper introduces a joint distribution alignment strategy, which aligns both marginal and conditional distributions to handle complex domain shifts in neural data. This approach is validated on real and simulated datasets, demonstrating its effectiveness in improving BCI performance across sessions.

Table 14: Hyperparameters for SD-Net training.  

<table><tr><td>Hyperparameters</td><td>Values</td></tr><tr><td>Learning Rate</td><td>0.002</td></tr><tr><td>Batch Size</td><td>10</td></tr><tr><td>Dim of Latent</td><td>256</td></tr><tr><td>Epoch</td><td>60</td></tr><tr><td>λ1,λ2</td><td>0.1, 0.1</td></tr><tr><td>λ3,λ4</td><td>0.1, 0.1</td></tr><tr><td>λ5,λ6</td><td>0.1, 1</td></tr></table>

# C.4 NoMAD

NoMAD (Nonlinear Manifold Alignment with Dynamics) Karpowicz et al. [2022] is a novel method to stabilize brain-computer interface (BCI) decoding performance over time. The approach leverages the low-dimensional manifold structure and dynamics of neural activity, using unsupervised learning to align neural data across different time periods. By incorporating recurrent neural network (RNN) models to capture neural dynamics and an alignment network to map neural data to a consistent manifold, NoMAD allows the initial decoder to maintain high accuracy without requiring additional labeled data or frequent recalibration. This method was validated on monkey motor task datasets, demonstrating superior decoding stability and performance compared to existing methods, paving the way for more practical and robust BCI systems

# C.5 Cycle-GAN

Cycle-GAN Ma et al. [2023] uses Cycle-Consistent Adversarial Networks to align neural activity recorded on different days, enabling a fixed decoder trained on an initial day to maintain accurate

Table 15: Hyperparameters for NoMAD training.  

<table><tr><td>Hyperparameters</td><td>Values</td></tr><tr><td>Initial learning rate</td><td>10</td></tr><tr><td>Batch size</td><td>5</td></tr><tr><td>NLL cost weight</td><td>100000</td></tr><tr><td>NLL ramping epochs</td><td>0.00001</td></tr><tr><td>KL ramping epochs</td><td>0.1</td></tr><tr><td>KL weight on initial conditions</td><td>90</td></tr><tr><td>KL weight on controller outputs</td><td>0.01</td></tr></table>

Table 16: Hyperparameters for Cycle-GAN training.  

<table><tr><td>Hyperparameters</td><td>Values</td></tr><tr><td>Batch size</td><td>256</td></tr><tr><td>Discriminator (D1) learning rate</td><td>0.01</td></tr><tr><td>Discriminator (D2) learning rate</td><td>0.01</td></tr><tr><td>Generator (G1) learning rate</td><td>0.001</td></tr><tr><td>Generator (G2) learning rate</td><td>0.001</td></tr><tr><td>Number of training epochs</td><td>200</td></tr></table>

predicutions without requiring frequent recalibration. Unlike previous methods, Cycle-GAN operates directly on the full-dimensional neural signals, avoiding information loss from dimensionality reduction and offering greater robustness and ease of training. The approach outperforms prior alignment techniques like ADAN and Procrustes-based methods, making it a promising solution for long-term iBCI applications.

# C.6 ADAN

ADAN Farshchian et al. [2018] combines a deep learning-based neural autoencoder with an EMG predictor to extract a low-dimensional representation of neural signals while simultaneously predicting movement intent. To stabilize the BMI over time, they implement domain adaptation techniques, including Canonical Correlation Analysis (CCA), Kullback-Leibler Divergence Minimization (KLDM), and a new Adversarial Domain Adaptation Network (ADAN). ADAN, which aligns the probability distributions of residuals from neural signal reconstructions, outperforms other methods and requires minimal data to adapt, offering a more robust and consistent interface for users.

Table 17: Hyperparameters for ADAN training.  

<table><tr><td>Hyperparameters</td><td>Values</td></tr><tr><td>Dim of Decoder Latent</td><td>10</td></tr><tr><td>Batch Size of Decoder</td><td>64</td></tr><tr><td>Epochs of Decoder</td><td>400</td></tr><tr><td>Learning Rate of Decoder</td><td>0.0001</td></tr><tr><td>Decoder layers</td><td>1</td></tr><tr><td>Epochs of ADAN</td><td>200</td></tr><tr><td>Batch Size of ADAN</td><td>4</td></tr><tr><td>Learning Rate of Discriminator</td><td>0.00001</td></tr><tr><td>Learning Rate of Generator</td><td>0.0001</td></tr></table>

# 535 C.7 POYO-1

537 POYO-1 Azabou et al. [2024] is a large-scale pre-trained model based on a Transformer architecture designed for neural population decoding, which aims to integrate neural data across experiments, individuals, and laboratories. The core innovation lies in directly converting each neural spike into a Token, preserving the fine temporal structure, and utilizing the PerceiverIO architecture to compress long sequence data to reduce computational cost. The model solves the problem of no correspondence between neurons across sessions by Unit Embedding and Session Embedding, and supports few-shot transfer learning and fast adaptation to new datasets. Trained on a diverse dataset covering 27,373

neural units from seven nonhuman primates, POYO-1 significantly improves decoding performance on complex behavioral tasks such as random object tracking, providing an efficient and scalable unified framework for brain-computer interface and neurodynamics research.

Table 18: Hyperparameters for POYO-1 training.  

<table><tr><td>Hyperparameters</td><td>Values</td></tr><tr><td>Num of Token</td><td>512</td></tr><tr><td>Hidden Dim</td><td>128</td></tr><tr><td>Num of Attention Head</td><td>8</td></tr><tr><td>Num of Layers</td><td>24</td></tr><tr><td>Len of Context</td><td>1s</td></tr><tr><td>Epochs</td><td>400</td></tr><tr><td>Batch Size</td><td>total 1400</td></tr><tr><td>Learning Rate of Fine-Tune</td><td>0.0001</td></tr><tr><td>Learning Rate of Pretrain</td><td>0.0003</td></tr></table>

# C.8 Neural Data Transformer 2 Multi-Context (NDT2 Multi)

NDT2 Ye et al. [2024] is a Transformer-based neural spiking activity model, which significantly improves the adaptation speed and performance of Brain-Computer Interface (iBCI) decoding tasks through multi-context pre-training across sessions, subjects and tasks, combining spatio-temporal attention and context embedding. NDT2 Multi uses neural data from multiple sessions to jointly train the model to enhance the adaptability of the model to inter-session differences.

Table 19: Hyperparameters for NDT2 Multi training.  

<table><tr><td>Hyperparameters</td><td>Values</td></tr><tr><td>Hidden Dim</td><td>512</td></tr><tr><td>Num of Attention Head</td><td>8</td></tr><tr><td>Transformer Layers</td><td>6</td></tr><tr><td>Learning Rate</td><td>0.0001 - 0.0004</td></tr><tr><td>Dropout</td><td>0.1</td></tr><tr><td>Early Stopping</td><td>20</td></tr><tr><td>Batch Size</td><td>64</td></tr><tr><td>Len of Context</td><td>600 ms</td></tr></table>

# D Gradient Propagation Analysis for Gumbel-Sinkhorn Networks

# D.1 Problem Formulation

Given a log-probability matrix  $\mathbf{L} \in \mathbb{R}^{C \times C}$  which obtained by our channel permutation network, we seek to solve the combinatorial optimization problem:

$$
\mathbf {P} = \arg \max  _ {\mathbf {P} \in \mathcal {P} _ {C}} \left\langle \mathbf {L}, \mathbf {P} \right\rangle , \tag {30}
$$

where  $\mathcal{P}_C$  denotes the set of  $C\times C$  permutation matrices. Direct differentiation through the discrete arg max operator is infeasible due to its non-smooth nature.

# D.2 Differentiable Reparameterization with Gumbel Noise

Following Jang et al. [2017b], we inject Gumbel-distributed noise  $\epsilon_{i,j} \sim \mathrm{Gumbel}(0,1)$  into the logits:

$$
\tilde {\mathbf {L}} _ {i, j} = \mathbf {L} _ {i, j} + \gamma \epsilon_ {i, j}, \tag {31}
$$

where  $\gamma > 0$  controls the noise magnitude. This reparameterization preserves the original distributional properties while enabling gradient flow.

# D.3 Continuous Relaxation via Entropy-Regularized Optimal Transport

The Gumbel-perturbed logits are transformed into a doubly stochastic matrix  $\mathbf{M}$  through the Sinkhorn-Knopp algorithm Cuturi [2013]. Let  $\tau > 0$  be a temperature parameter:

$$
\mathbf {K} ^ {(0)} = \exp \left(\frac {\tilde {\mathbf {L}}}{\tau}\right). \tag {32}
$$

Alternating row and column normalizations are applied for  $T$  iterations:

$$
\mathbf {R} ^ {(t)} = \operatorname {d i a g} \left(\mathbf {K} ^ {(t - 1)} \mathbf {1} _ {N}\right) ^ {- 1}, \tag {33}
$$

$$
\mathbf {K} ^ {(t)} = \mathbf {R} ^ {(t)} \mathbf {K} ^ {(t - 1)}, \tag {34}
$$

$$
\mathbf {C} ^ {(t)} = \operatorname {d i a g} \left(\mathbf {1} _ {N} ^ {\top} \mathbf {K} ^ {(t)}\right) ^ {- 1}, \tag {35}
$$

$$
\mathbf {K} ^ {(t)} = \mathbf {K} ^ {(t)} \mathbf {C} ^ {(t)}, \tag {36}
$$

where  $\mathbf{1}_N$  is a column vector of ones. The final doubly stochastic matrix is  $\mathbf{M} = \mathbf{K}^{(T)}$ .

# D.4 Differentiability of the Sinkhorn Operator

Proposition D.1 (Implicit Gradient Computation). The Jacobian  $\nabla_{\bar{\mathbf{L}}}\mathbf{M}$  can be computed via implicit differentiation of the Sinkhorn iterations Cuturi [2013], Mena et al. [2018].

Proof. Let  $S(\tilde{\mathbf{L}} / \tau)$  denote the Sinkhorn operator. The gradient chain through  $T$  iterations is:

$$
\frac {\partial \mathbf {M}}{\partial \tilde {\mathbf {L}}} = \prod_ {t = 1} ^ {T} \frac {\partial \mathbf {K} ^ {(t)}}{\partial \mathbf {K} ^ {(t - 1)}} \cdot \frac {\partial \mathbf {K} ^ {(0)}}{\partial \tilde {\mathbf {L}}}. \tag {37}
$$

Each term  $\frac{\partial\mathbf{K}^{(t)}}{\partial\mathbf{K}^{(t - 1)}}$  is derived from the row/column scaling operations, which are element-wise differentiable. Full derivations are provided in Mena et al. [2018].

# D.5 Convergence to Exact Permutations

Proposition D.2 (Discrete Limit). As  $\tau \to 0^{+}$ ,  $\mathbf{M}$  converges almost surely to the permutation matrix  $\mathbf{P}$  obtained by the Hungarian algorithm on  $\tilde{\mathbf{L}}$ .

Proof. When  $\tau \to 0^{+}$ , the entries of  $\mathbf{K}^{(0)}$  satisfy:

$$
\lim  _ {\tau \rightarrow 0 ^ {+}} \exp \left(\frac {\tilde {\mathbf {L}} _ {i , j}}{\tau}\right) = \left\{\begin{array}{l l}1&\text {i f} (i, j) = \arg \max  _ {k, l} \tilde {\mathbf {L}} _ {k, l}\\0&\text {o t h e r w i s e}\end{array}. \right. \tag {38}
$$

The Sinkhorn iterations preserve the dominant permutation pattern, recovering the Hungarian solution Mena et al. [2018].

# NeurIPS Paper Checklist

The checklist is designed to encourage best practices for responsible machine learning research, addressing issues of reproducibility, transparency, research ethics, and societal impact. Do not remove the checklist: The papers not including the checklist will be desk rejected. The checklist should follow the references and follow the (optional) supplemental material. The checklist does NOT count towards the page limit.

Please read the checklist guidelines carefully for information on how to answer these questions. For each question in the checklist:

- You should answer [Yes], [No], or [NA].  
- [NA] means either that the question is Not Applicable for that particular paper or the relevant information is Not Available.  
- Please provide a short (1–2 sentence) justification right after your answer (even for NA).

The checklist answers are an integral part of your paper submission. They are visible to the reviewers, area chairs, senior area chairs, and ethics reviewers. You will be asked to also include it (after eventual revisions) with the final version of your paper, and its final version will be published with the paper.

The reviewers of your paper will be asked to use the checklist as one of the factors in their evaluation. While "[Yes]" is generally preferable to "[No]", it is perfectly acceptable to answer "[No]" provided a proper justification is given (e.g., "error bars are not reported because it would be too computationally expensive" or "we were unable to find the license for the dataset we used"). In general, answering "[No]" or "[NA]" is not grounds for rejection. While the questions are phrased in a binary way, we acknowledge that the true answer is often more nuanced, so please just use your best judgment and write a justification to elaborate. All supporting evidence can appear either in the main paper or the supplemental material, provided in appendix. If you answer [Yes] to a question, in the justification please point to the section(s) where related material for the question can be found.

IMPORTANT, please:

- Delete this instruction block, but keep the section heading "NeurIPS Paper Checklist",  
- Keep the checklist subsection headings, questions/answers and guidelines below.  
- Do not modify the questions and only use the provided macros for your answers.

# 1. Claims

Question: Do the main claims made in the abstract and introduction accurately reflect the paper's contributions and scope?

Answer: [Yes]

Justification: Yes, our abstract and introduction include the claims which reflect our contribution and scope.

Guidelines:

- The answer NA means that the abstract and introduction do not include the claims made in the paper.  
- The abstract and/or introduction should clearly state the claims made, including the contributions made in the paper and important assumptions and limitations. A No or NA answer to this question will not be perceived well by the reviewers.  
- The claims made should match theoretical and experimental results, and reflect how much the results can be expected to generalize to other settings.  
- It is fine to include aspirational goals as motivation as long as it is clear that these goals are not attained by the paper.

# 2. Limitations

Question: Does the paper discuss the limitations of the work performed by the authors?

Answer: [Yes]

Justification: Yes, in the last section, we discuss the limitations of our work.

# Guidelines:

- The answer NA means that the paper has no limitation while the answer No means that the paper has limitations, but those are not discussed in the paper.  
- The authors are encouraged to create a separate "Limitations" section in their paper.  
- The paper should point out any strong assumptions and how robust the results are to violations of these assumptions (e.g., independence assumptions, noiseless settings, model well-specification, asymptotic approximations only holding locally). The authors should reflect on how these assumptions might be violated in practice and what the implications would be.  
- The authors should reflect on the scope of the claims made, e.g., if the approach was only tested on a few datasets or with a few runs. In general, empirical results often depend on implicit assumptions, which should be articulated.  
- The authors should reflect on the factors that influence the performance of the approach. For example, a facial recognition algorithm may perform poorly when image resolution is low or images are taken in low lighting. Or a speech-to-text system might not be used reliably to provide closed captions for online lectures because it fails to handle technical jargon.  
- The authors should discuss the computational efficiency of the proposed algorithms and how they scale with dataset size.  
- If applicable, the authors should discuss possible limitations of their approach to address problems of privacy and fairness.  
- While the authors might fear that complete honesty about limitations might be used by reviewers as grounds for rejection, a worse outcome might be that reviewers discover limitations that aren't acknowledged in the paper. The authors should use their best judgment and recognize that individual actions in favor of transparency play an important role in developing norms that preserve the integrity of the community. Reviewers will be specifically instructed to not penalize honesty concerning limitations.

# 3. Theory assumptions and proofs

Question: For each theoretical result, does the paper provide the full set of assumptions and a complete (and correct) proof?

Answer: [Yes]

Justification: Yes, in the appendix, we provide the key assumptions and proofs of our approach

# Guidelines:

- The answer NA means that the paper does not include theoretical results.  
- All the theorems, formulas, and proofs in the paper should be numbered and cross-referenced.  
- All assumptions should be clearly stated or referenced in the statement of any theorems.  
- The proofs can either appear in the main paper or the supplemental material, but if they appear in the supplemental material, the authors are encouraged to provide a short proof sketch to provide intuition.  
- Inversely, any informal proof provided in the core of the paper should be complemented by formal proofs provided in appendix or supplemental material.  
- Theorems and Lemmas that the proof relies upon should be properly referenced.

# 4. Experimental result reproducibility

Question: Does the paper fully disclose all the information needed to reproduce the main experimental results of the paper to the extent that it affects the main claims and/or conclusions of the paper (regardless of whether the code and data are provided or not)?

Answer: [Yes]

Justification: Yes, in the experimental section and appendix, we provide the hyperparameters and experimental procedure for reproducing our method.

Guidelines:

- The answer NA means that the paper does not include experiments.  
- If the paper includes experiments, a No answer to this question will not be perceived well by the reviewers: Making the paper reproducible is important, regardless of whether the code and data are provided or not.  
- If the contribution is a dataset and/or model, the authors should describe the steps taken to make their results reproducible or verifiable.  
- Depending on the contribution, reproducibility can be accomplished in various ways. For example, if the contribution is a novel architecture, describing the architecture fully might suffice, or if the contribution is a specific model and empirical evaluation, it may be necessary to either make it possible for others to replicate the model with the same dataset, or provide access to the model. In general, releasing code and data is often one good way to accomplish this, but reproducibility can also be provided via detailed instructions for how to replicate the results, access to a hosted model (e.g., in the case of a large language model), releasing of a model checkpoint, or other means that are appropriate to the research performed.  
- While NeurIPS does not require releasing code, the conference does require all submissions to provide some reasonable avenue for reproducibility, which may depend on the nature of the contribution. For example  
(a) If the contribution is primarily a new algorithm, the paper should make it clear how to reproduce that algorithm.  
(b) If the contribution is primarily a new model architecture, the paper should describe the architecture clearly and fully.  
(c) If the contribution is a new model (e.g., a large language model), then there should either be a way to access this model for reproducing the results or a way to reproduce the model (e.g., with an open-source dataset or instructions for how to construct the dataset).  
(d) We recognize that reproducibility may be tricky in some cases, in which case authors are welcome to describe the particular way they provide for reproducibility. In the case of closed-source models, it may be that access to the model is limited in some way (e.g., to registered users), but it should be possible for other researchers to have some path to reproducing or verifying the results.

# 5. Open access to data and code

Question: Does the paper provide open access to the data and code, with sufficient instructions to faithfully reproduce the main experimental results, as described in supplemental material?

Answer: [Yes]

Justification: Yes, we upload the code in the supplementary file and list the link of open data source in the appendix.

# Guidelines:

- The answer NA means that paper does not include experiments requiring code.  
- Please see the NeurIPS code and data submission guidelines (https://nips.cc/public/guides/CodeSubmissionPolicy) for more details.  
- While we encourage the release of code and data, we understand that this might not be possible, so "No" is an acceptable answer. Papers cannot be rejected simply for not including code, unless this is central to the contribution (e.g., for a new open-source benchmark).  
- The instructions should contain the exact command and environment needed to run to reproduce the results. See the NeurIPS code and data submission guidelines (https://nips.cc/public/guides/CodeSubmissionPolicy) for more details.  
- The authors should provide instructions on data access and preparation, including how to access the raw data, preprocessed data, intermediate data, and generated data, etc.  
- The authors should provide scripts to reproduce all experimental results for the new proposed method and baselines. If only a subset of experiments are reproducible, they should state which ones are omitted from the script and why.

- At submission time, to preserve anonymity, the authors should release anonymized versions (if applicable).  
- Providing as much information as possible in supplemental material (appended to the paper) is recommended, but including URLs to data and code is permitted.

# 6. Experimental setting/details

Question: Does the paper specify all the training and test details (e.g., data splits, hyperparameters, how they were chosen, type of optimizer, etc.) necessary to understand the results?

Answer: [Yes]

Justification: Yes, in the appendix, we provide the hyperparameters of our method.

Guidelines:

- The answer NA means that the paper does not include experiments.  
- The experimental setting should be presented in the core of the paper to a level of detail that is necessary to appreciate the results and make sense of them.  
- The full details can be provided either with the code, in appendix, or as supplemental material.

# 7. Experiment statistical significance

Question: Does the paper report error bars suitably and correctly defined or other appropriate information about the statistical significance of the experiments?

Answer: [Yes]

Justification: Yes, we report error bar in our experiment results.

Guidelines:

- The answer NA means that the paper does not include experiments.  
- The authors should answer "Yes" if the results are accompanied by error bars, confidence intervals, or statistical significance tests, at least for the experiments that support the main claims of the paper.  
- The factors of variability that the error bars are capturing should be clearly stated (for example, train/test split, initialization, random drawing of some parameter, or overall run with given experimental conditions).  
- The method for calculating the error bars should be explained (closed form formula, call to a library function, bootstrap, etc.)  
- The assumptions made should be given (e.g., Normally distributed errors).  
- It should be clear whether the error bar is the standard deviation or the standard error of the mean.  
- It is OK to report 1-sigma error bars, but one should state it. The authors should preferably report a 2-sigma error bar than state that they have a  $96\%$  CI, if the hypothesis of Normality of errors is not verified.  
- For asymmetric distributions, the authors should be careful not to show in tables or figures symmetric error bars that would yield results that are out of range (e.g. negative error rates).  
- If error bars are reported in tables or plots, The authors should explain in the text how they were calculated and reference the corresponding figures or tables in the text.

# 8. Experiments compute resources

Question: For each experiment, does the paper provide sufficient information on the computer resources (type of compute workers, memory, time of execution) needed to reproduce the experiments?

Answer: [Yes]

Justification: Yes, in the experiment section, we provide the information on the computer resources.

Guidelines:

- The answer NA means that the paper does not include experiments.

- The paper should indicate the type of compute workers CPU or GPU, internal cluster, or cloud provider, including relevant memory and storage.  
- The paper should provide the amount of compute required for each of the individual experimental runs as well as estimate the total compute.  
- The paper should disclose whether the full research project required more compute than the experiments reported in the paper (e.g., preliminary or failed experiments that didn't make it into the paper).

# 9. Code of ethics

Question: Does the research conducted in the paper conform, in every respect, with the NeurIPS Code of Ethics https://neurips.cc/public/EthicsGuidelines?

Answer: [Yes]

Justification: Yes, our work conforms to the NeurIPS Code of Ethics.

Guidelines:

- The answer NA means that the authors have not reviewed the NeurIPS Code of Ethics.  
- If the authors answer No, they should explain the special circumstances that require a deviation from the Code of Ethics.  
- The authors should make sure to preserve anonymity (e.g., if there is a special consideration due to laws or regulations in their jurisdiction).

# 10. Broader impacts

Question: Does the paper discuss both potential positive societal impacts and negative societal impacts of the work performed?

Answer: [NA]

Justification: Our work does not address societal impacts.

Guidelines:

- The answer NA means that there is no societal impact of the work performed.  
- If the authors answer NA or No, they should explain why their work has no societal impact or why the paper does not address societal impact.  
- Examples of negative societal impacts include potential malicious or unintended uses (e.g., disinformation, generating fake profiles, surveillance), fairness considerations (e.g., deployment of technologies that could make decisions that unfairly impact specific groups), privacy considerations, and security considerations.  
- The conference expects that many papers will be foundational research and not tied to particular applications, let alone deployments. However, if there is a direct path to any negative applications, the authors should point it out. For example, it is legitimate to point out that an improvement in the quality of generative models could be used to generate deepfakes for disinformation. On the other hand, it is not needed to point out that a generic algorithm for optimizing neural networks could enable people to train models that generate Deepfakes faster.  
- The authors should consider possible harms that could arise when the technology is being used as intended and functioning correctly, harms that could arise when the technology is being used as intended but gives incorrect results, and harms following from (intentional or unintentional) misuse of the technology.  
- If there are negative societal impacts, the authors could also discuss possible mitigation strategies (e.g., gated release of models, providing defenses in addition to attacks, mechanisms for monitoring misuse, mechanisms to monitor how a system learns from feedback over time, improving the efficiency and accessibility of ML).

# 11. Safeguards

Question: Does the paper describe safeguards that have been put in place for responsible release of data or models that have a high risk for misuse (e.g., pretrained language models, image generators, or scraped datasets)?

Answer: [NA]

Justification: Our work poses no such risks.

# Guidelines:

- The answer NA means that the paper poses no such risks.  
- Released models that have a high risk for misuse or dual-use should be released with necessary safeguards to allow for controlled use of the model, for example by requiring that users adhere to usage guidelines or restrictions to access the model or implementing safety filters.  
- Datasets that have been scraped from the Internet could pose safety risks. The authors should describe how they avoided releasing unsafe images.  
- We recognize that providing effective safeguards is challenging, and many papers do not require this, but we encourage authors to take this into account and make a best faith effort.

# 12. Licenses for existing assets

Question: Are the creators or original owners of assets (e.g., code, data, models), used in the paper, properly credited and are the license and terms of use explicitly mentioned and properly respected?

Answer: [Yes]

Justification: Yes, we have mentioned it in the appendix.

# Guidelines:

- The answer NA means that the paper does not use existing assets.  
- The authors should cite the original paper that produced the code package or dataset.  
- The authors should state which version of the asset is used and, if possible, include a URL.  
- The name of the license (e.g., CC-BY 4.0) should be included for each asset.  
- For scraped data from a particular source (e.g., website), the copyright and terms of service of that source should be provided.  
- If assets are released, the license, copyright information, and terms of use in the package should be provided. For popular datasets, paperswithcode.com/datasets has curated licenses for some datasets. Their licensing guide can help determine the license of a dataset.  
- For existing datasets that are re-packaged, both the original license and the license of the derived asset (if it has changed) should be provided.  
- If this information is not available online, the authors are encouraged to reach out to the asset's creators.

# 13. New assets

Question: Are new assets introduced in the paper well documented and is the documentation provided alongside the assets?

Answer: [NA]

Justification: Our work does not release new assets.

# Guidelines:

- The answer NA means that the paper does not release new assets.  
- Researchers should communicate the details of the dataset/code/model as part of their submissions via structured templates. This includes details about training, license, limitations, etc.  
- The paper should discuss whether and how consent was obtained from people whose asset is used.  
- At submission time, remember to anonymize your assets (if applicable). You can either create an anonymized URL or include an anonymized zip file.

# 14. Crowdsourcing and research with human subjects

Question: For crowdsourcing experiments and research with human subjects, does the paper include the full text of instructions given to participants and screenshots, if applicable, as well as details about compensation (if any)?

# Answer: [NA]

Justification: Our work uses publicly available data from human experiments and does not involve research with human subjects.

# Guidelines:

- The answer NA means that the paper does not involve crowdsourcing nor research with human subjects.  
- Including this information in the supplemental material is fine, but if the main contribution of the paper involves human subjects, then as much detail as possible should be included in the main paper.  
- According to the NeurIPS Code of Ethics, workers involved in data collection, curation, or other labor should be paid at least the minimum wage in the country of the data collector.

# 15. Institutional review board (IRB) approvals or equivalent for research with human subjects

Question: Does the paper describe potential risks incurred by study participants, whether such risks were disclosed to the subjects, and whether Institutional Review Board (IRB) approvals (or an equivalent approval/review based on the requirements of your country or institution) were obtained?

# Answer: [NA]

Justification: Again, our work does not involve research with human subjects.

# Guidelines:

- The answer NA means that the paper does not involve crowdsourcing nor research with human subjects.  
- Depending on the country in which research is conducted, IRB approval (or equivalent) may be required for any human subjects research. If you obtained IRB approval, you should clearly state this in the paper.  
- We recognize that the procedures for this may vary significantly between institutions and locations, and we expect authors to adhere to the NeurIPS Code of Ethics and the guidelines for their institution.  
- For initial submissions, do not include any information that would break anonymity (if applicable), such as the institution conducting the review.

# 16. Declaration of LLM usage

Question: Does the paper describe the usage of LLMs if it is an important, original, or non-standard component of the core methods in this research? Note that if the LLM is used only for writing, editing, or formatting purposes and does not impact the core methodology, scientific rigorousness, or originality of the research, declaration is not required.

# Answer: [NA]

Justification: The core method development in our work dose not invoke LLMs.

# Guidelines:

- The answer NA means that the core method development in this research does not involve LLMs as any important, original, or non-standard components.  
- Please refer to our LLM policy (https://neurips.cc/Conferences/2025/LLM) for what should or should not be described.