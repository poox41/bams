# Multi-Task EEG Diffusion Framework for Stroke Rehabilitation

Anonymous submission

# Abstract

Stroke is one of the leading causes of long-term motor disability worldwide, imposing a substantial burden on individuals, families, and healthcare systems. Innovative rehabilitation strategies, such as motor imagery-based brain-computer interfaces (MI-BCIs), are essential to promote recovery and improve functional outcomes. However, existing MI-BCI approaches face several key challenges, including poor generalizability due to inter-patient variability; the absence of an effective framework for functional assessment that can quantitatively predict motor recovery levels, e.g., Fugl-Meyer Assessment (FMA) scores, from EEG signals; and the lack of patient-specific data augmentation methods. To address these limitations, we propose a unified EEG-based framework capable of simultaneously performing motor imagery classification, hemiplegic side detection, and, importantly, for the first time, predicting functional recovery based on MI-BCI data. Our approach integrates a diffusion model tailored to the spatio-temporal characteristics of EEG signals, featuring a decoupled neural architecture with rotary spatial encoding and autoregressive temporal fusion. To alleviate the problem of data scarcity, we design two augmentation strategies: previous frame-based generation and high-level sample fusion, both specifically adapted to the unique properties of stroke-related EEG. Extensive experiments demonstrate the superior performance and generalizability of the proposed method on all tasks, highlighting its potential for use in the real world in personalized stroke rehabilitation.

# Introduction

Brain-computer interface (BCI) technology facilitates direct communication between the brain and external devices by interpreting neural signals (Wolpaw et al. 2002). EEG-based BCIs, in particular, have gained significant interest due to their non-invasive nature, portability, and cost-effectiveness. By measuring electrical activity resulting from neural oscillations in the scalp, EEG provides valuable real-time insights into brain states (Zhang, Zhong, and Liu 2024; Zhang et al. 2025; Chen et al. 2025). BCIs utilize signal preprocessing, feature extraction, and classification/regression algorithms to infer human intentions, cognitive or mental states, and neurological conditions (Zhang, Zhong, and Liu 2024) (Tang et al. 2023). In addition, they offer novel communication pathways and rehabilitation approaches for individuals with motor, cognitive, or language impairments, making EEG-based BCI a promising tool for rehabilitation purposes.

EEG-based BCIs have shown promise in neurorehabilitation, particularly for motor disabilities after stroke (Lim et al. 2022). Using neuroplasticity, these systems can help restore motor function and enhance traditional therapy. Stroke remains one of the leading causes of long-term motor disability worldwide (Mane, Chouhan, and Guan 2020), with millions affected annually and many requiring extensive rehabilitation. This places a heavy burden on individuals and healthcare systems. Innovative approaches such as MI-BCI are needed to improve recovery outcomes and reduce rehabilitation time (Grefkes and Fink 2020). However, several challenges persist: (i) MI-BCI methods suffer from low generalizability due to limited data and high interpatient variability, especially regarding hemiplegic side; (ii) there is no effective algorithm for assessing the rehabilitation efficacy of MI-BCI EEG, relying instead on burdensome behavioral tests; (iii) existing EEG augmentation methods are designed for healthy subjects and do not address stroke-specific factors such as lesion location or data quality issues; (iv) most current approaches address stroke rehabilitation tasks in isolation, lacking a unified multi-task solution.

To address the aforementioned challenge, we put forth a comprehensive solution for multiple stroke rehabilitation tasks, addressing three tasks simultaneously: motor imagery classification, hemiplegic side detection, and functional recovery prediction. We propose a novel frame-wise diffusion generation model that fully takes into account the properties of EEG signals from stroke patients. EEG generation framework that uses intermediate features of the task-specific encoder and predictor to characterize EEG samples and employs an autoregressive mechanism to fuse historical frame information, which is then used as conditional input for a diffusion network to achieve diverse, yet physiologically plausible, EEG generation. The main contributions of our paper include:

i) Our work provides a comprehensive solution for multiple stroke rehabilitation tasks. In particular, this is the first time that the functional recovery prediction task has been introduced in a motor imagery dataset of stroke patients. The proposed method enables a precise prediction of the current functional recovery level during the patient's MIBCI, thus establishing a foundation for future dynamic adaptation of rehabilitation plans and the provision of a

customized stroke rehabilitation program.

ii) We propose a novel diffusion model that incorporates a spatiotemporal decoupled neural architecture and performs frame-wise diffusion generation. By integrating two effective augmentation strategies, the model achieves high fidelity, enhanced diversity, and improved computational efficiency in the generation of EEG data.  
iii) The proposed method demonstrates superiority over existing state-of-the-art performance in three distinct tasks and shows notable generalizability, even in the cross-subject scenario, which makes it suitable for implementation in authentic clinical settings.

# Related Work

# Motor Imaginary Classification Methods

Recently, deep learning models have been successfully applied in the motor imagery classification task. CNNs are used to extract spatial features directly from raw data (Mane et al. 2021; Alnaanah, Wahdow, and Alrashdan 2023), while hybrid CNN-RNN architectures model temporal dependencies (Sartipi and Cetin 2024). The recently proposed deep learning-based method integrates attention mechanisms. For example, ATCNet (Altaheri, Muhammad, and Alsulaiman 2022) used multi-head self-attention to prioritize discriminative EEG features, achieves state-of-the-art performance.

A growing body of research has focused on the implementation of EEG-based MI classification in stroke rehabilitation. Based on the findings of (Irimia et al. 2018; Vavoulis, Figueiredo, and Vourvopoulos 2023), researchers have explored the development of innovative rehabilitation training methods, such as the active rehabilitation training method, which uses EEG-based classification models to provide personalized rehabilitation training to stroke patients. The use of common deep learning methods (Cao et al. 2022; Wang et al. 2023; Liu et al. 2024) for the purpose of EEG-based MI classification for stroke patients has resulted in further improvements in model performance. This progress also makes the integration of EEG-based motion imagery classification into stroke rehabilitation protocols a promising avenue to improve motor function recovery in stroke patients.

# Diffusion-based EEG Generation

Data augmentation (DA) has been widely used to improve the performance and robustness of deep learning models by artificially increasing the number of training data. Although generative adversarial networks (GANs) and variational autoencoders (VAEs) have demonstrated potential in data augmentation, they also exhibit critical limitations: GANs frequently suffer from mode collapse and training instability (Che et al. 2016), while VAEs tend to generate oversmoothed signals lacking temporal specificity (Dokumentov and Hyndman 2022). These shortcomings motivate the exploration of diffusion models for the generation of electrophysiological signals. Soingern et al. (Soingern et al. 2023) explored the use of the diffusion probabilistic model (DPM) based on the WaveGrad architecture (Chen et al. 2020) for augmentation of motor imagery EEG. It demonstrates superior cross-subject generalization compared to conventional

GAN approaches. Chen et al. (Chen et al. 2024) introduced TransDiff, a transformer-based DPM that advances multiparadigm EEG generation. Although these methodologies are capable of generating EEGs, none are tailored to specific clinical scenarios.

# Methodology

# Overall Framework

As shown in Fig. 1, our method consists of three stages: first, independent train encoders and predictors for each task; second, with ECs extracted by the encoders as input, causal autoregressive conditional blocks generate historical description code, which serves as the conditions for the diffusion process of frame generation; and finally, generate new EEG samples with two augmentation strategies to optimize the predictor.

# Feature Encoder and Predictor Design

For each EEG sample, we perform a baseline correction for each of them and convert it into four different overlapping frequency bands: [8-12] Hz, [12-20] Hz, [20-30] Hz, and [30-40] Hz through bandpass filtering (Chai et al. 2017). The filtered outputs are subsequently stacked to form a 4D tensor  $(N \times F \times n_{ch} \times n_{f})$  (Mane et al. 2021). Here,  $N$  is used to represent the number of samples;  $F$  represents the number of frames in the current EEG sample;  $n_{ch}$  is the number of electrode channels of the EEG data; and  $n_{f}$  is the number of frequency bands.

The approach in this paper is designed for multiple stroke rehabilitation tasks, including motor imagery classification, detection of the hemiplegic side, and prediction of functional recovery. For each task, we train its own feature encoder and predictor, but the basic architecture of the model is consistent across tasks. The feature encoder is mainly made up of convolutional blocks for temporal and spatial processing, respectively. The convolutional layers obtain intermediate outputs with temporal information, and we apply self-attention on the temporal dimension of these outputs to enable the model to capture important temporal-related patterns. The output of the feature encoder is defined as the EEG-Semantic Feature (abbreviated as  $EC$ ) as follow:

$$
E C ^ {k} = \mathcal {E} ^ {k} (X), k \in \{1, 2, \dots , n _ {c} \} \tag {1}
$$

where  $X$  denotes a EEG sample consisting of a total of  $F$  frames,  $n_c$  denotes the number of tasks. Following the feature encoder, it is an MLP-based predictor network which is used to output the probability that an EEG sample belongs to a certain class. It is worth mentioning that the output for the functional recovery prediction task is a predicted score, rather than a probability for any specific class. The detailed structure of the encoder and predictor is provided in the supplementary material.

# Frame-wise Diffusion Generation

# Semantic Guided Condition

An inherent property of EEG is its high temporal resolution, which renders frame-based generation methods more

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/0250f083-dfa6-4ffa-8539-7223638a9a3a/170e1f4ec449c7ccea200047a8fe865c0bad80b8c641cec9893b52f81dfe9a54.jpg)  
Figure 1: The proposed framework including three stages: task-specific pretrain, frame-by-frame diffusion generation, and fine-tune predictor.

suitable for the task of generating EEG data. The frame-based generation method, on the other hand, shows an efficiency advantage over methods that generate the entire sample at once, as the output has a smaller dimension, making it converge more quickly. Thus, we construct the generation model  $G$  based on autoregressive form that allows frame-by-frame generation where process can factorizes as:

$$
\begin{array}{l} \boldsymbol {P} (X | C) = \boldsymbol {P} (x _ {1}, x _ {2} \dots x _ {F} | C) \\ = \prod_ {f} ^ {F} G \left(x _ {f} \mid C, x _ {0}, x _ {1} \dots x _ {f - 1}\right) \tag {2} \\ \end{array}
$$

where the probability distribution of  $X$  under condition  $C$  is denoted by  $P(X|C)$ .

To promote the generation of samples with enhanced task discriminative features, we employ intermediate features  $(EC)$  from the pre-trained encoder to construct the generation conditions rather than ground truth labels that cannot capture intrinsic differences among samples within the same category. Given a set of  $EC$  from different tasks, we employ a learnable adapter layer with parameters  $W$  to map multiple  $EC$  to the input space of the generation model with the same shape of the EEG frame as Eq. (3):

$$
C = W ^ {\left(n _ {c h} n _ {f}\right) \left(n _ {c} d _ {c}\right)} C O N C A T \left(\left[ E C ^ {1}; E C ^ {2}; \dots E C ^ {n _ {c}} \right]\right) \tag {3}
$$

where  $d_{c}$  represents the dimension of  $EC$ .

# Frame by Frame Condition Generation

To generate EEG frames with diversity rather than simply regress to the next frame, we integrate the generative mechanism of the diffusion model (Ho, Jain, and Abbeel 2020) (Deng et al. 2024), which is known for its superior generation quality and its ability to produce a wide variety of results. The proposed framework decomposes EEG generation into Historical Condition Generation and Frame-wise Diffusion.

In Historical Condition Generation, a transformer block-based model (Vaswani et al. 2017) named Causal Autogeneous Condition Blocks (abbreviated as CAC) first processes the mapped task condition  $C$  and preceding frames  $(x_0, x_1, \dots, x_{i-1})$  producing time-evolving feature vectors  $c_i$  that encode accumulated previous spatiotemporal information:

$$
c _ {i} = C A C \left(C, x _ {0}, x _ {1}, \dots , x _ {i - 1}\right) \tag {4}
$$

The  $c_{i}$  is used to guide the subsequent Frame-wise Diffusion to generate the  $i$ -th frame.

In Frame-wise Diffusion, a modified U-Net with MLP-based residual block (abbreviated as  $FCD$ ) performs noise estimation for each frame under frame-wise condition  $c_{i}$ :  $FCD$  takes the time step  $t$ , the noised EEG frame  $x_{i}^{t}$  along the condition  $c_{i}$  as input and outputs the prediction of the noise added to the EEG frame  $\hat{\epsilon}^{t}$  at step  $t$ :

$$
\hat {\epsilon} ^ {t} = F C D \left(c _ {i}, x _ {i} ^ {t}, t\right) \tag {5}
$$

The loss function  $\mathcal{L}$  can be formulated as follows:

$$
\mathcal {L} = E _ {t, i} \left(\| \epsilon^ {t} - \hat {\epsilon} ^ {t} \| ^ {2}\right) \tag {6}
$$

where  $\epsilon^t$  represents the ground-truth standard Gaussian noise sampled in the  $t$ -th step.

# Spatial and Temporal Attention in CAC

Unlike the toGrid operation, which places each channel in a grid tensor based on its positional placement, we concatenate the batch and temporal dimensions of the input EEG sample set, transforming it from  $(b,s,n_{ch},n_f)$  to  $(bs,n_{ch},n_f)$ , where  $b$  is the batch size,  $s$  is the sequence length  $(0\leq s\leq F)$ . We then apply attention across the spatial dimension  $n_{ch}$ , i.e., every electrode channel in one frame is viewed as a token. It employs rotary position embeddings (RoPE) (Su et al. 2024) to encode the positional relationships between electrodes: each electrode's physical position (both horizontal and vertical coordinates in the 10-20 system) is embedded into the Query and Key vectors through horizontal position encoding for the first half of feature dimensions and vertical position encoding for the second half. In contrast to the grid method, direct position embedding circumvents the drawback of the input tensor becoming very sparse.

After several spatial-wise transformer blocks, the following transformer blocks are designed to be temporal-wise focused. In these blocks, we re-separate the batch and temporal dimensions and merge the  $n_{ch}$  (channels) and  $n_f$  (number of frequency bands) dimensions, transforming the data from  $(bs, n_{ch}, n_f)$  to  $(b, s, n_{ch}n_f)$ , enabling attention is applied across the temporal dimension.

To enable the model to perceive the temporal information in the EEG data, we apply rotated positional encodings to each frame. This allows the model to understand the relative positions between two different frame tokens, which enhances its ability to capture the sequential nature of EEG signals. During training, we apply the causal mask to prevent a token from attending to any tokens that come after it in the sequence, ensuring that the prediction for each token depends only on the previous tokens. The detailed structure of the CAC is provided in the supplementary material.

# Two Augmentation Strategies for Predictor Finetuning

The constructed generative model serves as the foundation for subsequent improvement of classifier performance through two complementary data augmentation strategies for predictor fine-tuning: sample revamp (SR) and category recombination (CR).

Sample revamp: The SR strategy uses real frames to generate future frames to balance fidelity, diversity, and computational efficiency. Specifically, we first extract its multi-task condition and retain the initial  $k$  real frames as the anchor. The subsequent frames are then regenerated using the proposed diffusion model  $G$ . Given that the model is trained on a relatively small clinical dataset, directly generating EEG samples from standard Gaussian noise often results in generated samples that deviate significantly from the original samples. Therefore, we initialize the denoising process for

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/0250f083-dfa6-4ffa-8539-7223638a9a3a/0e8dd94262de9f24410a88251121876eac005acb25c8a8672983307f0dd26162.jpg)  
Figure 2: Process of category recombination (CR) strategy.

each frame  $f$  from the fixed  $T$  th step noise distribution  $(X_T^f\sim q(x_0^f))$  as starting points for reverse p-sampling  $p_{\theta}(x_{t - 1}^{f}|x_{t}^{f})$  where  $1\leq t\leq T$ , rather than the standard Gaussian distribution. Such a compressed sampling strategy provides a trade-off between diversity and reliability of the generated samples, while also reducing the computational complexity during inference.

Category recombination: Because stroke patients have involuntary body tremors when performing motor imagery tasks and have difficulty maintaining attention, the sample quality of the EEG signals from stroke patients differs significantly from that of healthy subjects, and mixing their signals with oculoelectric and myoelectric components is unavoidable. For this reason, some samples from the original dataset may not match the labels. Thus, the CR strategy aims to acquire more diversified and quality-assured samples. This objective is to be achieved by generating samples based on the combination of high-quality sample features.

Specifically, our pipeline begins with quality-aware sample selection. Initially, the task-specific embedding-confidence pairs  $(EC$ , cross-entropy) are computed for all samples. Then, the top  $40\%$  most confident examples per task are retained and subsequently shuffled to form "significant sets". As shown in Fig. 2, during generation, we recombine  $EC$  vectors from significant sets of different tasks (matched by the index in the significant sets) to synthesize novel samples and assign them the corresponding labels. This process engenders clinically meaningful combinations that are not present in the original recordings. For example, it generates samples that blend features of left hemiplegia with a specific level of rehabilitation progress.

# Training Pipeline

The training pipeline is meticulously designed with a three-stage procedure to ensure optimal performance. The encoder

and predictor undergo an initial pretraining phase for a maximum of  $n_1$  epochs, the purpose of which is to establish robust feature representations. This is followed by a generator optimization phase that lasts for a maximum of  $n_2$  epochs. In this phase, the generator learns to produce synthetic samples conditioned on the features that were learned during the initial pre-training phase of the predictor. To ensure smoothness of the generated EEG samples and the removal of physiologically irrelevant frequency components, an 8-40 Hz bandpass filter is applied to all generated EEG samples. Finally, the predictor enters a fine-tuning stage of maximum  $n_3$  epochs using the generated samples. The parameter setting is provided in the supplementary material.

# Experiment

# Dataset Description

HS Stroke MI dataset: A total of 15 stroke patients (11 left hemiplegia, four right hemiplegia) were recruited, and we constructed the HS Stroke MI dataset for this study. Each patient underwent 20 days of EEG recording sessions, with 80 trials each day, each trial lasting 17 seconds and divided into three stages: a nine-second preparation, a four-second motor imagery, and a four-second feedback. EEG data were recorded at a sampling rate of  $256\mathrm{Hz}$  using 11 channels. The study was conducted and approved by the Ethics Committee (2020(044)). All procedures adhered to the principles of the Declaration of Helsinki, and the study was prospectively registered in a publicly accessible clinical trial registry. The details of the dataset are included in the supplementary materials. In addition to EEG data, this dataset also includes the FMA score, the global gold standard for evaluating sensorimotor impairment in stroke patients, obtained through clinical behavioral assessments. This dataset will be made publicly available after the paper is accepted.

Stroke50 MI dataset: The Stroke50 dataset (Liu et al. 2024) is a standard MI dataset that contains multichannel EEG recordings of 50 acute stroke patients (28 left hemiplegia, 22 right hemiplegia) performing standardized motor imagery (MI) tasks. Each participant completed 40 trials of a computerized hand-grasping paradigm, with trials structured in three phases: (1) a two-second instructional cue indicating left or right hand movement; (2) a four-second active imagery period where patients visualized grasping a sphere while observing corresponding hand motion videos; and (3) a two-second rest interval between trials. The recordings were acquired at  $500\mathrm{Hz}$  using a 33-channel configuration comprising 30 EEG electrodes positioned according to the 10-20 system.

# Task Description

We perform three tasks to validate the effectiveness of the proposed method.

- Motor imagery classification of left/right hand: aim to decode neural activity associated with imagined movements of the left or right hand which can assist stroke patients in motor rehabilitation by providing feedback;  
- Hemiplegic side detection: use EEG to determine which side of the limb was primarily affected by the stroke

for understanding the lateralized neurological deficits in stroke patients;

- Functional recovery prediction: predict the FMA score based on EEG data, which is a clinical measure of motor recovery, thus providing quantitative information on the patient's rehabilitation progress and allows clinicians to monitor recovery more effectively.

# Performance Comparison

We employ two distinct cross-validation strategies: K-fold  $(k = 5)$  and Leave-One-Subject-Out (LOSO), to rigorously evaluate the model performance. Experiments were run on Ubuntu 20.04 with Intel(R) Xeon(R) CPU E5-2620 v4 @ 2.10GHz CPU, 236GB RAM, and NVIDIA GeForce GTX 1080 Ti  $(11\mathrm{GB})\times 4$  using PyTorch 1.13.0 and CUDA 12.2.

To benchmark the performance of our method, we conduct comprehensive comparisons with state-of-the-art motor imagery decoding models, including: EEGNet (Lawhern et al. 2018), FBCNet (Mane et al. 2021), Min2Net (Gu et al. 2023), TS-SEFFNet (Li et al. 2021), IFNet (Wang, Yao, and Wang 2023), TWFB+DGFMDRM (Liu et al. 2024) and ATCNet (Altaheri, Muhammad, and Alsulaiman 2022). In Table 1, the quantitative results across all three tasks demonstrate that our approach consistently outperforms these baselines in all evaluation metrics: accuracy, F1-score, and Kappa for MI classification task; accuracy for hemiplegic side detection task; Mean Absolute Error (MAE) for the prediction of functional recovery. Among the various comparison methods, the one with the most similar performance is ATCNet. Our proposed method achieved a standard deviation of  $1.17\%$  for kfold strategy in MI classification accuracy, while ATCNet reported a standard deviation of  $1.35\%$  for kfold strategy. Based on five repeated experiments  $(n = 5)$ , we performed Welch's t-test and yielding a  $p$ -value  $4.53 \times 10^{-4}$ . This indicates that the improvement introduced by our method is statistically significant. Other evaluation tasks yield the same conclusion, but due to space constraints, we will not list them individually.

We extend the experiments on Stroke50 dataset (Liu et al. 2024) to validate the proposed Method on dual task scenario, which is a standard EEG dataset for the MI task of stroke patients. For further comparison, we only select the top-performing methods presented in Table 1. However, this dataset contains only data relevant to motor imagery classification and hemiplegic side detection tasks, lacking FMA scores obtained from different stroke patients. Consequently, the present study can only assess the performance of the proposed methodology in the initial two tasks. For fair comparison, we also use only these two task conditions (motor imagery and hemiplegic side) for training and generation on the HS dataset. Table 2 presents the MI classification and hemiplegic side detection results on two datasets. Compared with the scenario involving all three task conditions, the performance of the proposed method under two conditions exhibits a slight degradation. Nevertheless, the proposed method demonstrates superiority over alternative approaches when evaluated on both the HS dataset and the Stroke50 dataset.

<table><tr><td rowspan="2">Strategy</td><td rowspan="2">Method</td><td colspan="3">Motor Imaginary</td><td colspan="3">Hemiplegic Side</td><td>Functional Recovery</td></tr><tr><td>Accuracy (%)</td><td>F1-Score (%)</td><td>Kappa (%)</td><td>Accuracy (%)</td><td>F1-Score (%)</td><td>Kappa (%)</td><td>MAE</td></tr><tr><td rowspan="8">K-Fold</td><td>EEGNet</td><td>59.32</td><td>64.35</td><td>18.46</td><td>94.86</td><td>95.11</td><td>89.72</td><td>8.30</td></tr><tr><td>FBCNet</td><td>61.87</td><td>64.87</td><td>23.74</td><td>96.17</td><td>96.13</td><td>92.34</td><td>7.86</td></tr><tr><td>TWFB+DGFMDRM</td><td>64.51</td><td>65.31</td><td>28.23</td><td>95.25</td><td>96.42</td><td>93.31</td><td>-</td></tr><tr><td>Min2Net</td><td>67.55</td><td>68.58</td><td>35.10</td><td>98.20</td><td>98.23</td><td>96.40</td><td>6.15</td></tr><tr><td>TS-SEFFNet</td><td>63.10</td><td>67.74</td><td>26.21</td><td>97.71</td><td>97.76</td><td>95.42</td><td>5.31</td></tr><tr><td>IFNet</td><td>66.91</td><td>69.01</td><td>32.15</td><td>98.33</td><td>98.61</td><td>97.24</td><td>6.42</td></tr><tr><td>ATCNet</td><td>68.69</td><td>75.35</td><td>37.38</td><td>98.78</td><td>98.79</td><td>97.56</td><td>4.96</td></tr><tr><td>Ours</td><td>71.83</td><td>72.86</td><td>43.66</td><td>99.24</td><td>99.25</td><td>98.48</td><td>4.14</td></tr><tr><td rowspan="8">LOSO</td><td>EEGNet</td><td>53.95</td><td>58.66</td><td>7.90</td><td>68.21</td><td>-</td><td></td><td>9.34</td></tr><tr><td>FBCNet</td><td>55.68</td><td>61.61</td><td>11.36</td><td>70.85</td><td>-</td><td></td><td>8.30</td></tr><tr><td>TWFB+DGFMDRM</td><td>51.58</td><td>50.73</td><td>3.17</td><td>63.79</td><td>-</td><td></td><td>-</td></tr><tr><td>Min2Net</td><td>55.13</td><td>60.65</td><td>10.26</td><td>71.22</td><td>-</td><td></td><td>9.21</td></tr><tr><td>TS-SEFFNet</td><td>57.13</td><td>63.61</td><td>14.25</td><td>75.44</td><td>-</td><td></td><td>6.89</td></tr><tr><td>IFNet</td><td>58.24</td><td>63.77</td><td>15.75</td><td>78.83</td><td>-</td><td></td><td>6.13</td></tr><tr><td>ATCNet</td><td>58.72</td><td>64.10</td><td>17.44</td><td>78.38</td><td>-</td><td></td><td>5.49</td></tr><tr><td>Ours</td><td>61.69</td><td>66.12</td><td>23.38</td><td>83.98</td><td>-</td><td></td><td>4.83</td></tr></table>

Table 1: Performance comparison on HS Stroke MI dataset (three-task scenario). The best results are marked in bold, and the second best is underlined.  

<table><tr><td rowspan="2">Strategy</td><td rowspan="2">Method</td><td colspan="2">Motor Imaginary</td><td>Hemiplegic Side</td></tr><tr><td>HS</td><td>Stroke50</td><td>HS</td></tr><tr><td rowspan="6">K-Fold</td><td>FBCNet</td><td>61.87</td><td>65.14</td><td>92.34</td></tr><tr><td>Min2Net</td><td>64.32</td><td>66.25</td><td>98.42</td></tr><tr><td>TS-SEFFNet</td><td>63.10</td><td>61.22</td><td>97.71</td></tr><tr><td>IFNet</td><td>67.23</td><td>66.53</td><td>98.62</td></tr><tr><td>ATCNet</td><td>68.69</td><td>65.73</td><td>98.78</td></tr><tr><td>Ours</td><td>70.72</td><td>68.83</td><td>99.02</td></tr><tr><td rowspan="6">LOSO</td><td>FBCNet</td><td>55.68</td><td>53.53</td><td>72.45</td></tr><tr><td>Min2Net</td><td>57.32</td><td>57.10</td><td>74.30</td></tr><tr><td>TS-SEFFNet</td><td>57.13</td><td>52.24</td><td>75.44</td></tr><tr><td>IFNet</td><td>58.23</td><td>57.13</td><td>77.21</td></tr><tr><td>ATCNet</td><td>58.72</td><td>56.34</td><td>78.38</td></tr><tr><td>Ours</td><td>59.93</td><td>58.03</td><td>82.62</td></tr></table>

# Ablation Study

In Table 3, we do an ablation study of the two different augmentation strategies on both HS Stroke MI and Stroke50 datasets. The results demonstrate that both SR and CR contribute to the final performance improvements, though their impacts vary depending on the evaluation protocol. Specifically, SR exhibits influence under K-fold cross-validation, likely due to its enhancement of within-dataset or within-subject feature discriminability. In contrast, CR shows more pronounced benefits in the LOSO setting, suggesting its superior capability to improve model generalization by increasing sample diversity. A more substantial performance improvement can be achieved when the two strategies are applied jointly.

Table 2: Accuracy (%) on HS Stroke MI and Stroke50 datasets (two-task scenario). The best results are marked in bold, and the second best is underlined.  

<table><tr><td rowspan="2">Dataset</td><td colspan="2">Strategy</td><td colspan="2">Moter Imaginary</td><td colspan="2">Hemiplegic Side</td></tr><tr><td>SR</td><td>CR</td><td>K-Fold</td><td>LOSO</td><td>K-Fold</td><td>LOSO</td></tr><tr><td rowspan="4">HS</td><td>X</td><td>X</td><td>67.14</td><td>57.61</td><td>97.44</td><td>80.61</td></tr><tr><td>X</td><td>✓</td><td>66.75</td><td>59.88</td><td>97.32</td><td>84.10</td></tr><tr><td>✓</td><td>X</td><td>70.71</td><td>58.57</td><td>98.99</td><td>81.11</td></tr><tr><td>✓</td><td>✓</td><td>71.83</td><td>61.72</td><td>99.24</td><td>84.21</td></tr><tr><td rowspan="4">Stroke50</td><td>X</td><td>X</td><td>67.14</td><td>57.61</td><td>97.44</td><td>76.23</td></tr><tr><td>X</td><td>✓</td><td>69.23</td><td>58.21</td><td>98.44</td><td>77.25</td></tr><tr><td>✓</td><td>X</td><td>67.76</td><td>59.18</td><td>97.21</td><td>79.82</td></tr><tr><td>✓</td><td>✓</td><td>70.72</td><td>59.93</td><td>98.56</td><td>80.71</td></tr></table>

Table 3: The ablation study on two augmentation strategies: SR and CR on HS and Stroke 50 dataset. The best results are marked in bold, and the second best is underlined.

# Augmentation Strategy and Robustness Analysis

We further compare our proposed method against four established augmentation techniques, each doubling the original dataset size.

- Adding Noise: add Gaussian noise  $\mathcal{N}(0, 0.05 \times (\max - \min))$  to EEG samples;  
- Horizontal Flip: horizontally flip EEG samples according to electrode positions and invert left/right-hand labels at the same time;  
- Adversarial Generation (GAN): use the WGAN-GP algorithm and modify the network's output structure to generate new EEG samples with the consistent size with the original EEG samples;  
- Sample-based Diffusion: Train a diffusion model to generate complete EEG samples at once.

Our evaluation compares the impact of different data augmentation approaches on both MI EEG classification per

<table><tr><td rowspan="2">Method</td><td rowspan="2">Convergence Epochs</td><td colspan="2">MI</td></tr><tr><td>No Attack</td><td>PGD</td></tr><tr><td>w/o Augmentation</td><td>-</td><td>67.14</td><td>27.61</td></tr><tr><td>Adding Noise</td><td>-</td><td>65.35</td><td>35.45</td></tr><tr><td>Horizontal Flip</td><td>-</td><td>67.09</td><td>29.62</td></tr><tr><td>Adversary Generation (GAN)</td><td>125</td><td>69.39</td><td>44.01</td></tr><tr><td>Sample-based Diffusion</td><td>104</td><td>68.95</td><td>49.83</td></tr><tr><td>Ours</td><td>72</td><td>71.83</td><td>51.69</td></tr></table>

Table 4: MI classification accuracy and robustness comparison between different augmentation strategies on HS Stroke MI dataset. The best results are marked in bold, and the second best is underlined.

formance and robustness under adversarial attack. For robustness evaluation, we employ Projected Gradient Descent (PGD) attack with parameters  $\alpha = 0.001$ ,  $\epsilon = 0.002$ , and 20 iterations, which is a representative white-box adversarial threat model. As shown in Table 4, experimental results demonstrate that our proposed method outperforms all these baseline approaches. Specifically, our method achieves superior balance in all metrics. In addition, the proposed autoregressive architecture significantly reduces the output dimension at each step, leading to faster and stable convergence.

# Analysis of Multi-task Semantic Feature Conditioning

We propose a novel approach that fuses semantic features from multiple tasks to construct a comprehensive condition for the generation of EEG samples. To evaluate this methodology, we systematically compare several feature fusion strategies by assessing both classification accuracy, prediction effectiveness, and generation quality. The generation quality is measured by MSE similarity between original samples and generated samples, and the spectral coherence Coh in key electrode C3, which is commonly employed to analyze the phase and amplitude relationships between two signals in the frequency domain:

- Baseline: No semantic fusion, where the condition  $c$  is sampled from random noise  $\mathcal{N}(0, I)$ ;  
- Label Embedding: Using concatenated one-hot task label embeddings as the condition;  
- Single-Task Feature: Employing the semantic features from one specific task as the condition;  
- Multi-Task Fusion (Ours): Integrating semantic features across all tasks through our proposed fusion mechanism.

As shown in Table 5, the results demonstrate three key findings: i) It has been demonstrated that any form of condition, whether it be labels or semantic features, consistently outperforms the baseline random noise as the condition; ii) Any kind of single-task feature has been shown to yield substantial task-specific improvements. However, these features exhibit limited generalizability across different tasks;

<table><tr><td rowspan="2">Method</td><td colspan="3">Effectiveness</td><td colspan="2">Quality</td></tr><tr><td>MI(%)</td><td>HES(%)</td><td>FRP</td><td>MSE</td><td>Coh(C3)</td></tr><tr><td>C = z, z ~ N(0,1)</td><td>67.11</td><td>97.29</td><td>5.32</td><td>0.46</td><td>0.71</td></tr><tr><td>C = Embed(y1, ..., yn_c)</td><td>69.45</td><td>98.62</td><td>5.26</td><td>0.32</td><td>0.75</td></tr><tr><td>C = W × ECFMI</td><td>69.21</td><td>97.38</td><td>5.62</td><td>0.41</td><td>0.72</td></tr><tr><td>C = W × ECHES</td><td>67.16</td><td>99.38</td><td>4.68</td><td>0.25</td><td>0.78</td></tr><tr><td>C = W × ECFRP</td><td>67.61</td><td>98.96</td><td>4.36</td><td>0.26</td><td>0.78</td></tr><tr><td>Ours</td><td>71.83</td><td>99.24</td><td>4.14</td><td>0.22</td><td>0.80</td></tr></table>

Table 5: Comparison of different EC fusion methods on HS Stroke MI dataset. Motor Imagery (MI), Hemiplegic Side (HES), Functional Recovery Prediction (FRP). The best results are marked in bold, and the second best is underlined.

iii) The proposed multi-task fusion approach achieves balanced enhancement across a wide range of tasks. Our analysis suggests that comprehensive semantic fusion may better capture intrinsic relationships between EEG decoding tasks and exhibit closer alignment with original neural patterns in SR generation compared to baseline methods.

# Conclusion

We propose a unified Frame-by-Frame Diffusion (FFD) framework that addresses key challenges in EEG-based stroke rehabilitation, including low generalizability due to patient variability, the lack of real-time functional recovery assessment, limited stroke-specific data augmentation, and fragmented task modeling. Our method simultaneously performs motor imagery classification, hemiplegic side detection, and functional recovery prediction—marking the first integration of all three tasks in a single MI-BCI framework. The combination of task-aware semantic feature fusion and causal autoregressive conditioning enables the generation of high-quality EEG signals, preserving key task-relevant relationships. Experimental results show that our framework outperforms state-of-the-art methods across all three tasks, especially under challenging cases such as leave-one-subject-out scenario, where it achieves notably higher accuracy and superior generalizability. Furthermore, the model demonstrates a reduction in training time  $40\%$  compared to GAN-based approaches, highlighting both its efficiency and the quality of the generation. Our augmentation strategies: previous frame-based generation and high-level sample fusion-based generation, further enhance robustness and improve cross-subject generalization, making the model well-suited for real-world clinical deployment. The ablation study also reveals that each strategy individually contributes to improving performance. Furthermore, when the two strategies are integrated, they produce a significantly greater improvement. Furthermore, comparative analysis with other data augmentation techniques demonstrates the distinct advantages of our methods. These innovations establish a scalable and practical foundation for personalized stroke rehabilitation, enabling dynamic recovery monitoring and adaptive treatment planning under data constraints. In future, we will investigate models of other EEG tasks for stroke patients.

# References

Alnaanah, M.; Wahdow, M.; and Alrashdan, M. 2023. CNN models for EEG motor imagery signal classification. Signal, Image and Video Processing, 17(3): 825-830.  
Altaheri, H.; Muhammad, G.; and Alsulaiman, M. 2022. Physics-informed attention temporal convolutional network for EEG-based motor imagery classification. IEEE transactions on industrial informatics, 19(2): 2249-2258.  
Cao, L.; Wu, H.; Chen, S.; Dong, Y.; Zhu, C.; Jia, J.; and Fan, C. 2022. A novel deep learning method based on an overlapping time window strategy for brain-computer interface-based stroke rehabilitation. *Brain Sciences*, 12(11): 1502.  
Chai, J.; Chen, G.; Thangavel, P.; Dimitrakopoulos, G. N.; Kakkos, I.; Sun, Y.; Dai, Z.; Yu, H.; Thakor, N.; Bezerianos, A.; and Li, J. 2017. Identification of gait-related brain activity using electroencephalographic signals. In 2017 8th International IEEE/EMBS Conference on Neural Engineering (NER), 548-551.  
Che, T.; Li, Y.; Jacob, A. P.; Bengio, Y.; and Li, W. 2016. Mode regularized generative adversarial networks. arXiv preprint arXiv:1612.02136.  
Chen, M.; Gui, Y.; Su, Y.; Zhu, Y.; Luo, G.; and Yang, Y. 2024. Improving EEG Classification Through Randomly Reassembling Original and Generated Data with Transformer-based Diffusion Models. arXiv preprint arXiv:2407.20253.  
Chen, N.; Zhang, Y.; Zen, H.; Weiss, R. J.; Norouzi, M.; and Chan, W. 2020. Wavegrad: Estimating gradients for waveform generation. arXiv preprint arXiv:2009.00713.  
Chen, Z.; Matsubara, Y.; Sakurai, Y.; and Sun, J. 2025. Long-Term EEG Partitioning for Seizure Onset Detection. Proceedings of the AAAI Conference on Artificial Intelligence, 39(13): 14221-14229.  
Deng, H.; Pan, T.; Dao, H.; Luo, Z.; Cui, Y.; Lu, H.; Shan, S.; Qi, Y.; and Wang, X. 2024. Autoregressive Video Generation without Vector Quantization. arXiv preprint arXiv:2412.14169.  
Dokumentov, A.; and Hyndman, R. J. 2022. STR: Seasonal-Trend Decomposition Using Regression. INFORMS journal on data science.  
Grefkes, C.; and Fink, G. R. 2020. Recovery from stroke: current concepts and future perspectives. Neurological research and practice, 2(1): 17.  
Gu, X.; Deligianni, F.; Han, J.; Liu, X.; Chen, W.; Yang, G.-Z.; and Lo, B. 2023. Beyond supervised learning for pervasive healthcare. IEEE Reviews in Biomedical Engineering, 17: 42-62.  
Ho, J.; Jain, A.; and Abbeel, P. 2020. Denoising diffusion probabilistic models. Advances in neural information processing systems, 33: 6840-6851.  
Irimia, D. C.; Ortner, R.; Poboroniuc, M. S.; Ignat, B. E.; and Guger, C. 2018. High classification accuracy of a motor imagery based brain-computer interface for stroke rehabilitation training. Frontiers in Robotics and AI, 5: 130.

Lawhern, V. J.; Solon, A. J.; Waytowich, N. R.; Gordon, S. M.; Hung, C. P.; and Lance, B. J. 2018. EEGNet: a compact convolutional neural network for EEG-based brain-computer interfaces. Journal of neural engineering, 15(5): 056013.  
Li, Y.; Guo, L.; Liu, Y.; Liu, J.; and Meng, F. 2021. A temporal-spectral-based squeeze-and-excitation feature fusion network for motor imagery EEG decoding. IEEE Transactions on Neural Systems and Rehabilitation Engineering, 29: 1534-1545.  
Lim, J.; Lin, D.; Sohn, W. J.; McCrimmon, C. M.; Wang, P. T.; Nenadic, Z.; and Do, A. H. 2022. BCI-based Neuroprostheses and physiotherapies for stroke motor rehabilitation. In Neurorehabilitation technology, 509-524. Springer.  
Liu, H.; Wei, P.; Wang, H.; Lv, X.; Duan, W.; Li, M.; Zhao, Y.; Wang, Q.; Chen, X.; Shi, G.; et al. 2024. An EEG motor imagery dataset for brain computer interface in acute stroke patients. Scientific Data, 11(1): 131.  
Mane, R.; Chew, E.; Chua, K.; Ang, K. K.; Robinson, N.; Vinod, A. P.; Lee, S.-W.; and Guan, C. 2021. FBCNet: A multi-view convolutional neural network for brain-computer interface. arXiv preprint arXiv:2104.01233.  
Mane, R.; Chouhan, T.; and Guan, C. 2020. BCI for stroke rehabilitation: motor and beyond. Journal of neural engineering, 17(4): 041001.  
Sartipi, S.; and Cetin, M. 2024. Subject-independent deep architecture for EEG-based motor imagery classification. IEEE Transactions on Neural Systems and Rehabilitation Engineering.  
Soingern, N.; Sinsamersuk, A.; Chatnuntawech, I.; and Silpasuwanchai, C. 2023. Data Augmentation for EEG Motor Imagery Classification Using Diffusion Model. In International Conference on Data Science and Artificial Intelligence, 111-126. Springer.  
Su, J.; Ahmed, M.; Lu, Y.; Pan, S.; Bo, W.; and Liu, Y. 2024. Roformer: Enhanced transformer with rotary position embedding. Neurocomputing, 568: 127063.  
Tang, X.; Yang, C.; Sun, X.; Zou, M.; and Wang, H. 2023. Motor imagery EEG decoding based on multi-scale hybrid networks and feature enhancement. IEEE Transactions on Neural Systems and Rehabilitation Engineering, 31: 1208-1218.  
Vaswani, A.; Shazeer, N.; Parmar, N.; Uszkoreit, J.; Jones, L.; Gomez, A. N.; Kaiser, L.; and Polosukhin, I. 2017. Attention is all you need. Advances in neural information processing systems, 30.  
Vavoulis, A.; Figueiredo, P.; and Vourvopoulos, A. 2023. A review of online classification performance in motor imagery-based brain-computer interfaces for stroke neurorehabilitation. Signals, 4(1): 73-86.  
Wang, H.; Cao, L.; Huang, C.; Jia, J.; Dong, Y.; Fan, C.; and De Albuquerque, V. H. C. 2023. A novel algorithmic structure of EEG channel attention combined with Swin Transformer for motor patterns classification. IEEE Transactions on Neural Systems and Rehabilitation Engineering.

Wang, J.; Yao, L.; and Wang, Y. 2023. IFNet: An Interactive Frequency Convolutional Neural Network for Enhancing Motor Imagery Decoding From EEG. IEEE Transactions on Neural Systems and Rehabilitation Engineering, 31: 1900-1911.  
Wolpaw, J. R.; Birbaumer, N.; McFarland, D. J.; Pfurtscheller, G.; and Vaughan, T. M. 2002. Brain-computer interfaces for communication and control. Clinical neurophysiology, 113(6): 767-791.  
Zhang, K.; He, L.; Jiang, X.; Lu, W.; Wang, D.; and Gao, X. 2025. CognitionCapturer: Decoding Visual Stimuli from Human EEG Signal with Multimodal Information. Proceedings of the AAAI Conference on Artificial Intelligence, 39(13): 14486-14493.  
Zhang, Z.; Zhong, S.-h.; and Liu, Y. 2024. TorchEEGEMO: A deep learning toolbox towards EEG-based emotion recognition. Expert Systems with Applications, 249: 123550.

# Reproducibility Checklist

# 1. General Paper Structure

1.1. Includes a conceptual outline and/or pseudocode description of AI methods introduced (yes/partial/no/NA) yes  
1.2. Clearly delineates statements that are opinions, hypothesis, and speculation from objective facts and results (yes/no) yes  
1.3. Provides well-marked pedagogical references for less-familiar readers to gain background necessary to replicate the paper (yes/no) yes

# 2. Theoretical Contributions

2.1. Does this paper make theoretical contributions? (yes/no) yes  
If yes, please address the following points:  
2.2. All assumptions and restrictions are stated clearly and formally (yes/partial/no) yes  
2.3. All novel claims are stated formally (e.g., in theorem statements) (yes/partial/no) yes  
2.4. Proofs of all novel claims are included (yes/partial/no) yes  
2.5. Proof sketches or intuitions are given for complex and/or novel results (yes/partial/no) yes  
2.6. Appropriate citations to theoretical tools used are given (yes/partial/no) yes  
2.7. All theoretical claims are demonstrated empirically to hold (yes/partial/no/NA) yes  
2.8. All experimental code used to eliminate or disprove claims is included (yes/no/NA) NA

# 3. Dataset Usage

3.1. Does this paper rely on one or more datasets? (yes/no) yes  
If yes, please address the following points:

3.2. A motivation is given for why the experiments are conducted on the selected datasets (yes/partial/no/NA) yes  
3.3. All novel datasets introduced in this paper are included in a data appendix (yes/partial/no/NA) no  
3.4. All novel datasets introduced in this paper will be made publicly available upon publication of the paper with a license that allows free usage for research purposes (yes/partial/no/NA) yes  
3.5. All datasets drawn from the existing literature (potentially including authors' own previously published work) are accompanied by appropriate citations (yes/no/NA) yes  
3.6. All datasets drawn from the existing literature (potentially including authors' own previously published work) are publicly available (yes/partial/no/NA) yes  
3.7. All datasets that are not publicly available are described in detail, with explanation why publicly available alternatives are not scientifically satisficing (yes/partial/no/NA) yes

# 4. Computational Experiments

4.1. Does this paper include computational experiments? (yes/no) yes  
If yes, please address the following points:  
4.2. This paper states the number and range of values tried per (hyper-) parameter during development of the paper, along with the criterion used for selecting the final parameter setting (yes/partial/no/NA) yes  
4.3. Any code required for pre-processing data is included in the appendix (yes/partial/no) yes  
4.4. All source code required for conducting and analyzing the experiments is included in a code appendix (yes/partial/no) partial  
4.5. All source code required for conducting and analyzing the experiments will be made publicly available upon publication of the paper with a license that allows free usage for research purposes (yes/partial/no) yes  
4.6. All source code implementing new methods have comments detailing the implementation, with references to the paper where each step comes from (yes/partial/no) partial

4.7. If an algorithm depends on randomness, then the method used for setting seeds is described in a way sufficient to allow replication of results (yes/partial/no/NA) partial  
4.8. This paper specifies the computing infrastructure used for running experiments (hardware and software), including GPU/CPU models; amount of memory; operating system; names and versions of relevant software libraries and frameworks (yes/partial/no) yes  
4.9. This paper formally describes evaluation metrics used and explains the motivation for choosing these metrics (yes/partial/no) yes  
4.10. This paper states the number of algorithm runs used to compute each reported result (yes/no) yes  
4.11. Analysis of experiments goes beyond single-dimensional summaries of performance (e.g., average; median) to include measures of variation, confidence, or other distributional information (yes/no) yes  
4.12. The significance of any improvement or decrease in performance is judged using appropriate statistical tests (e.g., Wilcoxon signed-rank) (yes/partial/no) partial  
4.13. This paper lists all final (hyper-)parameters used for each model/algorithm in the paper's experiments (yes/partial/no/NA) yes