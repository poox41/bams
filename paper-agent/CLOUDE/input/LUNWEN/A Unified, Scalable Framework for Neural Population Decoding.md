# A Unified, Scalable Framework for Neural Population Decoding

Mehdi Azabou $^{1,*}$ , Vinam Arora $^{1}$ , Venkataramana Ganesh $^{1}$ , Xineng Mao $^{2,3}$ , Santosh Nachimuthu $^{1}$ , Michael J. Mendelson $^{1}$ , Blake Richards $^{2,4}$ , Matthew G. Perich $^{2,3}$ , Guillaume Lajoie $^{2,3}$ , Eva L. Dyer $^{1,*}$ $^{1}$  Georgia Tech,  $^{2}$  Mila,  $^{3}$  Université de Montréal,  $^{4}$  McGill University

# Abstract

Our ability to use deep learning approaches to decipher neural activity would likely benefit from greater scale, in terms of both model size and datasets. However, the integration of many neural recordings into one unified model is challenging, as each recording contains the activity of different neurons from different individual animals. In this paper, we introduce a training framework and architecture designed to model the population dynamics of neural activity across diverse, large-scale neural recordings. Our method first tokenizes individual spikes within the dataset to build an efficient representation of neural events that captures the fine temporal structure of neural activity. We then employ cross-attention and a PerceiverIO backbone to further construct a latent tokenization of neural population activities. Utilizing this architecture and training framework, we construct a large-scale multisession model trained on large datasets from seven nonhuman primates, spanning over 158 different sessions of recording from over 27,373 neural units and over 100 hours of recordings. In a number of different tasks, we demonstrate that our pretrained model can be rapidly adapted to new, unseen sessions with unspecified neuron correspondence, enabling few-shot performance with minimal labels. This work presents a powerful new approach for building deep learning tools to analyze neural data and stakes out a clear path to training at scale.

# 1 Introduction

Recent advances in machine learning, particularly in the context of large-scale pretrained models like GPT [1, 2, 3, 4], have showcased the immense potential of scaling up, both the terms of the size of datasets and models [5, 6]. Similarly, in neuroscience, there is a growing need for a foundational model that can bridge the gaps between diverse datasets, experiments, and individuals, allowing for a more holistic understanding of brain function and information processing [7]. The development of such a model would allow researchers to uncover underlying patterns and interactions within neural populations [8], and potentially allow for more robust decoding of brain states.

However, creating a large-scale neural decoding model that can effectively combine spiking datasets from various sources is a complex challenge [9]. One of the central challenges is the lack of a shared "vocabulary" in neural recordings. Unlike the case for text—wherein every document written in a given language shares a basic lexicon for tokenization—there is no one-to-one correspondence between neurons in different individuals. As such, every recording from a different individual involves a unique set of neurons that cannot be easily aligned with another set. An additional core challenge lies in the inherent variability of neuron sets observed across different days [10]. Even when monitoring the same individual, variability in electrode/tissue interface can lead to distinct

neuron sets which, despite advanced sorting methods, can lead to inconsistencies in input channels across sessions [11, 12, 9]. Overall, this lack of correspondence across recordingscomplicates the integration of information from different experiments and individuals, ultimately hampering efforts to construct a unified perspective on population-level interactions and dynamics in the brain.

In response to these challenges, we propose a new framework for large-scale training on neural spiking data called POYO (Pre-training On manY neurOns). This framework is designed to enable scalable and efficient training across multiple sessions of neural recordings, even when spanning different sets of neurons with no known correspondence. Our approach centers around a novel tokenization scheme that transforms individual neural action potentials, or "spikes", into discrete tokens, thereby preserving the neural code's finest temporal structure while simultaneously enhancing computational efficiency. The resulting tokenization not only allows for a more effective representation of neural activity but also paves the way for training on larger volumes of data. We combine this input tokenization method with an architecture that builds on the PerceiverIO [13] to compress the input spikes into a latent space and learns interactions across spikes in time and across neurons.

We evaluate the performance of our proposed approach on data from over 158 sessions from open electrophysiology datasets from seven non-human primates (NHPs), spanning over 27,373 units and 100 hours of recordings. We demonstrate that through pretraining on large amounts of data, we can transfer with very few samples (few-shot learning) and thus improve overall brain decoding performance. Our work not only presents an innovative framework for training large models on neuroscience datasets, but also offers insights into the scaling laws that govern decoding from neural populations. By enabling the development of large pretrained models for neural decoding, our approach advances the field of brain-machine interfaces and other decoding applications.

The main contributions of this work include:

- A framework for large-scale training on neural recordings: We present a novel framework for training transformer models end-to-end on multi-session and across-individual electrophysiology datasets derived from neural populations, enabling efficient and effective decoding from a diverse range of neural recordings.  
- Innovative spike-based tokenization strategies: We introduce a fundamentally different way to tokenize neural population activity. Our approach tokenizes individual spikes (events) across neural populations, preserving fine temporal structure and enhancing computational efficiency by adopting a sparse representation of the data.  
- Pre-trained models for neural decoding: We build two large pretrained models (POYO-1, POYO-mp) that can be fine-tuned on new sessions and across recordings from different animals and new behavioral tasks. We will make the weights and code available, and provide both pretrained models as a resource to the community.

# 2 Approach

The transformer architecture [14], originally introduced in the context of natural language processing (NLP), has shown remarkable flexibility and effectiveness in various domains, especially in the presence of large and diverse datasets [15, 3]. In this work, we explore how to leverage this versatility in the neural data domain.

# 2.1 Tokenizing neural population activity

Neurons communicate asynchronously using electrical impulses called spikes. The timing and frequency of spikes encode signals that convey information about the external world and coordinate the internal dialogue within the brain. In many neuroscience experiments, neural activity is recorded from the brain through multiple electrodes, and then processed [16] to extract the spiking events for a set of neural "units" [17].<sup>3</sup> The resulting data are multi-variate event-based sequences that are typically very sparse relative to the number of recorded time points.

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/9d325e5f5b11969905f6acc1235cce0a1d7f15f620eab884ab921f1dbec7d13c.jpg)  
Figure 1: Overview of our approach. Input spike tokens are compressed into a smaller set of latent tokens which are processed through multiple self-attention blocks, finally time-varying outputs are predicted by querying the latent space. All tokens in this model are assigned a timestamp, which are used towards rotary position encoding.

Neurons and their spikes are of course not independent of one another. Rather, they are part of a complex, interwoven tapestry of neural activity, with each spike contributing to a collective dialogue across billions of neurons. The true challenge and opportunity lie in interpreting these spikes not in isolation, but in the context of this broader "conversation."

When trying to scale up and train on many sessions of data, we are faced with the challenge of having recordings of neural conversations with completely different set of "speakers" for which we don't know the identity or their functional tuning (or what they respond to). This is because each time we record from the brain, we are tuning into a conversation between a new set of speakers. However, as with language, there is some reason to think that neurons are ultimately communicating on similar topics, e.g. sensations from the external world, internal states of the body, muscle commands, etc. In other words, the lexicon may be different, but everyone is talking about similar subjects. Despite the variability of our data, our aim is to decipher these "conversations" in a way that generalizes to new neural datasets without fixed or known correspondence across their inputs.

The neural tokenizer. Based upon these motivations, we propose a novel approach for tokenizing neural population activity where each spike is represented as a token (see Figure 1). In this case, each token can be defined in terms of which unit it came from (via a learnable embedding) and the time that the spike event was detected. By representing our data in this way, we never define or fix the expected number of units, and the model can ingest populations of arbitrary size, and thus can be trained across many datasets. At the same time, this approach also avoids having to specify a specific time resolution for the neural code, as is the case with binning, and gets rid of the accumulation of a lot of sparse tokens containing no events.

More concretely, we assign each unit a unique identifier and a corresponding  $D$ -dimensional learnable embedding. Let  $\mathrm{UnitEmbed}(\cdot)$  denote a lookup table that associates each unit to its unit embedding. Akin to word embeddings that encode semantic meaning and relationship between words, the unit embedding space encodes something about the "speaker's" identity and role in neural computation. A unit fires a sequence of spikes in a context window of time  $[0, T]$ . Each spike will be represented by a token characterized by  $(\mathbf{x}_i, t_i)$ , where

$$
\mathbf {x} _ {i} = \operatorname {U n i t E m b e d} (\text {s p i k e i ' s u n i t})
$$

is the learned embedding associated with the unit that emitted the spike and  $t_i$  is the event timestamp.

Collectively, and for an arbitrary set of units, we combine all the spikes into a sequence of length  $M$ . The neural population activity is represented by  $[\mathbf{x}_1,\dots ,\mathbf{x}_M]$  and their corresponding times  $[t_1,\ldots ,t_M]$ . While the size of our context window  $T$  stays fixed,  $M$  will vary depending on the number of units in the population and their firing rates (see Figure 1). Note that all spikes from a specific unit have the same unit embedding, and only differ in their timing.

# 2.2 Building the latent space

Compressing the input sequence. Rather than processing the input sequences with self-attention, which is quadratic in sequence length and can be expensive for long sequences, we use a perceiver encoder module [18] that summarizes the input sequence into a shortened "latent" sequence. Let's consider a sequence of  $M$  input tokens  $\mathbf{X} = [\mathbf{x}_1,\dots ,\mathbf{x}_M]$  and a sequence of learned latent tokens  $\mathbf{Z}_0 = [\mathbf{z}_{0,1},\ldots ,\mathbf{z}_{0,N}]$ , where  $\mathbf{z}_{0,i}\in \mathbb{R}^{D}$  and  $N\ll M$ . We use cross-attention to pull information from the input sequence into a compressed latent sequence. The queries  $\mathbf{Q} = \mathbf{W}_q\mathbf{Z}_0$  are a projection of the learned latent tokens  $\mathbf{Z}_0$  and the keys and values are a projection of the input tokens:  $\mathbf{K} = \mathbf{W}_k\mathbf{X}$  and  $\mathbf{V} = \mathbf{W}_v\mathbf{X}$ , respectively. The cross-attention operation can be expressed as follows:

$$
\mathbf {Z} _ {1} \leftarrow \operatorname {C r o s s - A t t n} (\underbrace {\mathbf {Q}} _ {\downarrow}, \underbrace {\mathbf {K}} _ {\downarrow}, \underbrace {\mathbf {V}} _ {\downarrow}) = \operatorname {s o f t m a x} \left(\frac {\mathbf {Q} \mathbf {K} ^ {T}}{\sqrt {d _ {k}}}\right) \mathbf {V}. \tag {1}
$$

We use the standard transformer block with pre-normalization layers and feed-forward nets.

Attention in the latent space. Following the compression of the input sequence through cross-attention, we apply multiple self-attention blocks on the latent token sequence, which now costs  $O(N^2)$  instead of  $O(M^2)$  with  $N \ll M$ . Let  $\mathbf{Z}_l$  denote the embedding of the latent tokens at the  $l$ th layer. The self-attention operation can be expressed as follows:

$$
\mathbf {Z} _ {l + 1} \leftarrow \text {S e l f - A t t n} (\overbrace {\mathbf {Q} , \mathbf {K}} ^ {\mathbf {Z} _ {l}}, \mathbf {V}) = \operatorname {s o f t m a x} \left(\frac {\mathbf {Q} \mathbf {K} ^ {T}}{\sqrt {d _ {k}}}\right) \mathbf {V} \tag {2}
$$

We denote the final latent sequence obtained after  $L$  layers as  $\mathbf{Z}_L = [\mathbf{z}_{L,1},\dots ,\mathbf{z}_{L,N}]$

# 2.3 Encoding relative timing information

To incorporate timing information, we leverage rotary position encoding (RoPE) [19] across all attention layers in the architecture. Unlike traditional position encoding methods that inject absolute position information into the token's embedding, RoPE applies a rotation operation in the query, key embedding space, allowing each token in a sequence to attend to others based on its relative positional information.

Recall that each input token  $i$  has an associated timestamp  $t_i$ . We will also assign a timestamp to each of the latent tokens: we divide the latent tokens into groups of equal size and spread each group uniformly over the context window  $[0, T]$ . This method allows us to capture temporal relationships between the latent tokens and the input tokens, enabling a temporal understanding of the encoded sequence. By distributing the latent tokens evenly within the context window  $[0, T]$ , we create a structured temporal representation, which preserves and propagates temporal information all the way through the model. A detailed formulation of the relative encoding can be found in Appendix A.1.

# 2.4 Querying the latent space

Having built a latent space which can encode and model any population of units, we now want a flexible way to readout behavioral variables. The output of the latent encoder is the latent sequence of size  $N$ , while the desired output can be any arbitrary sequence of length  $P$ . Let us consider the task of hand velocity decoding for example, in the context window  $[0, T]$ , the length of the output sequence will depend on the sampling frequency. Since we aspire to train on datasets sourced from various labs, the sampling rate can differ significantly. We thus need a flexible mechanism for predicting outputs of varying lengths and querying from the neural activity at specific points in time.

We define a sequence of output tokens  $\mathbf{Y}_0 = [\mathbf{y}_{0,1},\dots ,\mathbf{y}_{0,P}]$ , where  $P$  is the number of output time points, which can change across sequences. Each output token is defined by  $(\mathbf{y}_{0,i},t_i^{out})$ . Initially all the output tokens within a session are set to the same learned embedding  $\mathbf{y}_{0,i} = \mathbf{y}_0\in \mathbb{R}^D\forall i$ . The output  $\mathbf{Y}$  is obtained by querying the latent space through cross-attention:

$$
\mathbf {Y} \leftarrow \operatorname {C r o s s - A t t n} (\underbrace {\mathbf {Y} _ {0}} _ {\downarrow}, \underbrace {\mathbf {Z} _ {L}} _ {\downarrow}, \underbrace {\mathbf {V}} _ {\downarrow}) = \operatorname {s o f t m a x} \left(\frac {\mathbf {Q} \mathbf {K} ^ {T}}{\sqrt {d _ {k}}}\right) \mathbf {V} \tag {3}
$$

Since we use rotatory embeddings, and both the latent and output tokens have assigned timestamps, the querying mechanism can leverage the relative position of latent and output tokens to extract the temporally relevant context that enable prediction of the behavioral variable of interest.

Session embeddings. To account for variability of the experimental setups in real world settings, we propose to define a learnable session embedding which captures the hidden experimental variables. This information is injected into the output query  $\mathbf{y}_0$ , where again we use a lookup table to register each new session we encounter. To illustrate how we probe the model to generate an output, we can think about it as asking a question of the form:

"Predict [BEHAVIOR] at time [TIMESTAMP] under the experimental conditions of [SESSION ID]".

This produces a set of output tokens of the dimension of the number of queries which we then pass through an MLP to generate the behavioral variables of the desired dimension (e.g., 2D for hand velocities in a planar movement task).

# 2.5 Unit identification in new sessions

Our design of the unit embedding space allows our model to learn latent information about the units it encounters, as well as capture the relationship between units in the population. Given a new recording with unidentified units, we can transfer our model by mapping these new units into the unit embedding space. To do this, we introduce an approach that we call "unit identification", which leverages gradient descent to learn the embeddings of new units. In this approach, we freeze all existing weights of the model and simply add new rows to the UnitEmbed(\cdot) lookup table for each of the new units, as well as a new session embedding. Notably, the bulk of our model which maps the neural population activity to behavior is unchanged and is simply transferred to the new dataset. In our experiments, we find that this approach is surprisingly effective and allows us to rapidly integrate new datasets into the same underlying model. Further details and analysis on the robustness of this approach are presented in Appendix C.2.

# 3 Experiments

In this section, we demonstrate the promise of our approach for large-scale training and examine the benefit of scaling in neural population decoding.

# 3.1 Datasets and experiment setup

One of the key advantages of our approach is its ability to scale to handle large amounts of neural data, including sessions from different numbers of neurons, across different tasks and recording setups, and from different animals. Thus we set out to build a diverse dataset large enough to test our approach. We curated a multi-lab dataset with electrophysiological recordings from motor cortical regions, where neural population activity has been extensively studied [10], and deep learning tools and benchmarks have recently been established [27]. In total, we aggregated 178 sessions worth of data, spanning 29,453 units from the primary motor (M1), premotor (PMd), and primary somatosensory (S1) regions in the cortex of 9 nonhuman primates (see Table 1). We place this in the context of standard analyses within a single lab or paper which typically involve 10's of sessions and a few hundred neurons.

All of these neural recordings were collected while the animals performed various motor tasks that vary in their inherent complexity (see Figure 2A-B). The center-out (CO) task is relatively stereotyped, with the animal making a reach to one of eight targets after receiving a go cue, and then returning to the center. In contrast, the random target (RT) task is significantly more complex.

<table><tr><td>Study</td><td>Regions</td><td># Indiv</td><td># Sess</td><td># Units</td><td># In</td><td># Out</td><td>Tasks</td></tr><tr><td>Perich et al. [20, 21, 22, 23]</td><td>M1, PMd</td><td>4</td><td>117</td><td>11,557</td><td>143M</td><td>20M</td><td>CO, RT</td></tr><tr><td>Churchland et al. [24]</td><td>M1</td><td>2</td><td>9</td><td>1,728</td><td>706M</td><td>87M</td><td>CO</td></tr><tr><td>Makin et al. [25]</td><td>M1, S1</td><td>2</td><td>47</td><td>14,899</td><td>123M</td><td>15M</td><td>RT</td></tr><tr><td>Flint et al. [26]</td><td>M1</td><td>1</td><td>5</td><td>957</td><td>7.9M</td><td>0.3M</td><td>CO</td></tr><tr><td>NLB-Maze [27]</td><td>M1</td><td>1</td><td>1</td><td>182</td><td>3.6M</td><td>6.8M</td><td>Maze</td></tr><tr><td>NLB-RTT [27]</td><td>M1</td><td>1</td><td>1</td><td>130</td><td>1.5M</td><td>2.8M</td><td>RT</td></tr></table>

Table 1: Datasets used in this work. CO: Center-Out, RT: Random Target.

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/7be6f38a755ec68910d55af65d04f5c9de86966431d984e91bfa25aff72f3982.jpg)  
A

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/354acff97cec764968bfed3216217f533e2ccc7e258086f5911bb40e320b7f1e.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/c074b9274fd054701bc0d63ff9f05c61935c1b65f6170f46eff0e00895364b2c.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/fec02158edd577436a93fcf80cbd50afe2acf67be62264796b0463e6ee487b25.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/2cf0f5e979d6377f17a63cdca7a3bbe691cf76769a9b8a2b046995c6d803030c.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/5d158fba79cab4837988963da02542759391fd8866aaed441d0ada3f75981084.jpg)  
B

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/c8c9d267ad2b919f67f1a384a6f3f0aec7ac2c1bf7c751a158dfad07718e4640.jpg)  
Figure 2: Building a multi-session model spanning multiple animals and tasks. (A) Center-out reach and (B) Random target task [20], along with examples of true and predicted behavior (x,y velocities). In (C-D), we show the decoding performance for single-session models (gray) and the P0Y0-mp multi-session model (green).

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/f32956f32b9dfe978176217301711f49480314da953a1f8e32417b42cbdb6bde.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/1b02a887d973ede532aac476994fccc9102393cf480356a1e70bbe88ebaabea8.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/4fa8b154ad7689093c2151866c26deb7c07dd32939d072269d35ba3ab0821314.jpg)

The animals make continuous and self-paced movements with new targets appearing in succession at random locations in the workspace. In addition to the greater exploration of the workspace and heterogeneity in movements, this task allows individual to plan their next movement while finishing the execution of the current movement leading to greater complexity in neural dynamics. Other sources of variability that we find across labs include the: choice of pre-processing algorithms (spike sorting or threshold crossing analysis), type of controller (manipulandum, touch screen), and sampling rate when recording behavior (100Hz to 1kHz). We do not re-process the data or attempt to standardize it across labs or tasks. Further details on the datasets are provided in Appendix B.

Experiment setup. Throughout all of our experiments, we use a context window of  $1s$  and do not segment data into trials during training. We only use the trial structure when reporting the decoding performance, in particular, center-out sessions are evaluated during the reaching movement. We train the model with  $N = 512$  latent tokens and a dimension  $D = 128$ . We use the LAMB optimizer [28], and employ a cosine decay of the learning rate at the end of training. For every session, we holdout  $20\%$  of the trials for testing, and  $10\%$  for validation. We use 1-GPU and 8-GPU setups for single-session and multi-session models, respectively. All details can be found in Appendix A.

# 3.2 Testing the model on single sessions

To first investigate the performance of our architecture when trained on a single session, we trained single-session models on 100 different recording sessions acquired from three nonhuman primates (Monkey C, Monkey M, Monkey Ja), each containing anywhere from 10 to 106 minutes of data. In all of these recordings, the same behavioral task setup, behavioral recording apparatus (10 ms temporal resolution), and spike sorting procedure was used.

Across all 100 single-session models, we obtained an average R2 of 0.9347 on CO and 0.8402 for RT sessions. When we compared these single-session results with existing models for neural decoding, including a Wiener Filter, GRU and MLP [29], we found that our approach consistently outperforms these baselines, with even greater improvements observed on the RT task. Additionally, we found that our single-session models are stable for a wide range of hyperparameters (Appendix C.3).

# 3.3 POYO-mp: Building a large pretrained across-animal, multi-session model

To investigate the question of how training with more sessions of data can improve brain decoding, we trained a large model (POYO-mp, 24 layers) on all 100 sessions that we studied in our single-session analysis. In total, we used 9,789 units and 4,367 neuron-hours (number of neurons  $\times$  amount of time recorded) to train our POYO-mp model.

This model achieves an average test  $\mathrm{R}^2$  of 0.9512 on the center-out tasks and 0.8738 on the random target tasks, which is a marked improvement over the single-session average. When we compared the

<table><tr><td rowspan="2"></td><td rowspan="2">Method</td><td rowspan="2">Same animal, New day Monkey C - CO (2)</td><td colspan="2">New animal</td></tr><tr><td>Monkey T - CO (6)</td><td>Monkey T - RT (6)</td></tr><tr><td rowspan="4">From scratch</td><td>Wiener Filter</td><td>0.8860 ± 0.0149</td><td>0.6387 ± 0.0283</td><td>0.5922 ± 0.0901</td></tr><tr><td>GRU</td><td>0.9308 ± 0.0257</td><td>0.8041 ± 0.0232</td><td>0.6967 ± 0.1011</td></tr><tr><td>MLP</td><td>0.9498 ± 0.0119</td><td>0.8577 ± 0.0242</td><td>0.7467 ± 0.0771</td></tr><tr><td>POYO-[Single-session]</td><td>0.9682 ± 0.0111</td><td>0.9194 ± 0.0185</td><td>0.7800 ± 0.0702</td></tr><tr><td rowspan="4">Pre-trained</td><td>POYO-mp + Unit ID</td><td>0.9675 ± 0.0079</td><td>0.9012 ± 0.0271</td><td>0.7759 ± 0.0471</td></tr><tr><td>POYO-mp + Finetune</td><td>0.9708 ± 0.0116</td><td>0.9379 ± 0.0193</td><td>0.8105 ± 0.0561</td></tr><tr><td>POYO-1 + Unit ID</td><td>0.9677 ± 0.0096</td><td>0.9028 ± 0.0248</td><td>0.7788 ± 0.0548</td></tr><tr><td>POYO-1 + Finetune</td><td>0.9683 ± 0.0118</td><td>0.9364 ± 0.0132</td><td>0.8145 ± 0.0496</td></tr></table>

Table 2: Behavioral decoding results across neural recordings from four nonhuman primates performing two different tasks. All the baselines and the single-session model are trained from scratch, while P0Y0-mp and P0Y0-1 are pretrained. The standard deviation is reported over the sessions. The number of sessions in each dataset is contained in  $(\cdot)$  and the top performing models in each category are indicated in boldface (first) and underlined (second).

performance of our multi-session model to single-session models head-to-head (see Figure 2C-D), we found that across the board, multi-session training improves over single-sessions, and we observed even greater improvements for datasets with fewer trials (indicated by the size of the circles in the plot). On RT sessions, we observe an even bigger improvement over the single session models. These results suggest that there are significant benefits in joint-training across multiple sessions, especially when decoding more complex behaviors like the random target task.

Scaling analysis. By enabling multi-session training, we can start to ask questions about the extent to which having more data or more parameters can improve decoding (Figure 3). Thus, we studied the improvements obtained for three different depths of models, with  $\mathrm{L} = 6$  (3.8M),  $\mathrm{L} = 14$  (7.4M), and  $\mathrm{L} = 26$  (13M) layers (parameters). For both CO and RT tasks, we find that even at the same depth  $(\mathrm{L} = 6)$ , our 1 multi-session model shows an improvement over the average performance of 100 single-session models. We see further improvements with increasing the model depth, with the RT task benefiting even fur

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/3138f485063f8457007667ddae56b05a48b3c0d54a9504685da666763d7d7fd0.jpg)  
Figure 3: Scaling curves.  $\mathbb{R}^2$  is evaluated and averaged over the test splits on both CO and RT tasks. The single-session performance is the mean over 100 different models.

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/6c696812379038a00787ad53838e79f45d2531ca06e757b49dc00cc0c19f69f0.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/b0050bdbb5eef2affb78018127025f6a563386381faa6f36ffe44547160622fa.jpg)

ther from scaling. When we fix the model depth to  $\mathrm{L} = 6$ , and study how training jointly with more data contributes to improvement in performance, we find an improvement in performance when comparing single-session training (average 1.2M tokens) to training jointly on all RT sessions (26M tokens). When we also train jointly with other CO sessions (134M tokens in total), and increase model depth to help in accommodating the more growing and diverse training set, we continue seeing improvement in the decoding performance on RT sessions, accumulating to  $4\%$  over our single-session baseline.

# 3.4 Transferring to new sessions

After pretraining, we can then test on new sessions with unknown neurons using either the (i) unit identification approach we described in Section 2.5, or (ii) full finetuning of the model weights. Recall that when we use a unit identification approach, we freeze the weights of the model and only learn new unit and session embeddings.

Results on held out sessions from the same animals. We first tested the unit identification approach on held-out sessions from Monkey C that are unseen during training (Table 2, Left). In this case, we don't have correspondence between units in the training and the testing conditions. Surprisingly, we find that we can achieve comparable performance with unit identification on the pretrained model (0.9675) with that of the single-session models trained fully from scratch (0.9682). With further finetuning of the rest of the model's weights, we can improve the accuracy further (0.9708) to go beyond the accuracy of the single-session models. This highlights the robustness of our model and its flexibility to accommodate fresh data with even a simple input mapping (unit identification).

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/d2cfc93d17f27b00152710c6e0ca21bb1eb1a3ddce3a7045ee448ab8366718ca.jpg)  
(a) Monkey C, heldout CO session

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/ef7fcb47d1e5a3a14c5a43cecccb70ab0735af82d0815eada180816598e119a8.jpg)  
(b) Monkey T (new subject), RT session  
Figure 4: Sample and compute efficiency for training, unit identification, and fine-tuning approaches. On the left, we show the sample and compute efficiency for a heldout CO session. On the right, we plot the sample and compute efficiency for a new animal not seen during training.

We compare with the single session model and a GRU baseline (Figure 4A) with our multi-session model trained on the same number of trials. Both our single-session and finetuning approach achieve good performance scaling as we increase the number of samples, with the finetuning maintaining a gap over the single session models over the entire sampling space.

Results on a new animal performing the same tasks. Next we tested our model on 12 sessions from a completely new animal (6 CO sessions, 6 RT sessions from Monkey T) that was not included in the training of the model (Table 2, Right). When we applied our unit identification approach on the multi-session model (P0Y0-mp + Unit ID), we see a bit of a dip in overall accuracy from the single-session model (P0Y0-[Single-session]); however, when we fine-tune the weights of the model further, we achieve an accuracy of 0.9379 on CO, which is a significant improvement over all of the other baselines. For the RT task, the single session model is 0.7569 and with unit identification we achieve 0.7669 and with full fine-tuning we get up to 0.7916 (Figure 4B). These results are promising and show that we can use our pretrained model on new animals with a few minutes worth of labeled data.

Performance on the Neural Latents Benchmark (NLB). To understand how well our pre-trained model performs on data collected from new animals performing novel tasks with different equipment (example: touch screen vs. manipulandum), we applied our pretrained model to the MC-Maze (Monkey L) and MC-RTT (Monkey I) datasets from the NLB (Table 3)[27]. The NLB serves as a benchmark for neural representation learning and decoding and thus we can include other single-session baselines to our comparisons, including self-supervised models AutoLFADS [30] and NDT [31] which produce denoised firing rate estimates over which we fit a linear decoder (+ Linear), a supervised variant

<table><tr><td></td><td>Method</td><td>NLB-Maze</td><td>NLB-RTT</td></tr><tr><td rowspan="8">From scratch</td><td>Wiener Filter</td><td>0.7485</td><td>0.5438</td></tr><tr><td>GRU</td><td>0.8887</td><td>0.5951</td></tr><tr><td>MLP</td><td>0.8794</td><td>0.6953</td></tr><tr><td>AutoLFADS + Linear [30]</td><td>0.9062</td><td>0.5931</td></tr><tr><td>NDT + Linear [31]</td><td>0.8929</td><td>0.5895</td></tr><tr><td>NDT-Sup [32]</td><td>0.8708</td><td>0.4621</td></tr><tr><td>EIT [32]</td><td>0.8791</td><td>0.4691</td></tr><tr><td>POYO-[Single-session]</td><td>0.9470</td><td>0.6850</td></tr><tr><td rowspan="4">Pretrained</td><td>POYO-mp + Unit ID</td><td>0.8962</td><td>0.7107</td></tr><tr><td>POYO-mp + Finetune</td><td>0.9466</td><td>0.7318</td></tr><tr><td>POYO-1 + Unit ID</td><td>0.9329</td><td>0.7294</td></tr><tr><td>POYO-1 + Finetune</td><td>0.9482</td><td>0.7378</td></tr></table>

Table 3: Behavioral decoding results for datasets from the Neural Latents Benchmark [27]. Best performing model is in bold and second best model is underlined.

of NDT [32] (NDT-Sup), and EIT [32]. Both datasets contain single sessions from new animals performing movement tasks that we haven't seen during training.

On the NLB-Maze dataset, we obtain a R2 of 0.8952 after unit identification, which is competitive with the baselines. These results are surprising since we do not modify the model's weights, and yet our pretrained model yields competitive results on a dataset collected under very different conditions. When we finetune the model, we boost the performance even further establishing a  $4.4\%$  gap over the best baseline. Similar trends can be observed for the RTT task (Monkey I), with even larger  $(2\%)$  improvement after finetuning.

# 3.5 POYO-1: A multi-lab, multi-task model for neural decoding

Given the impressive transfer results of POYO-mp to datasets from different labs, we ask whether we can use our approach to build a model that spans even more diverse recording setups that we expect to encounter when trying to unify data from many sources. In total, we used datasets from seven non-human primates spanning three different labs, with a total of 27,373 units and 16,473 neuron-hours for training our model. We call this pretrained multi-lab, multi-task model POYO-1.

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/fa57e9ffcc637b180df63f26d0089d75d9384666e5ec7601d50db2ad60a58dec.jpg)  
A.  
Random target Controller: Touch sc

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/22487361432194fbd8280226614ab44ec3e5b06a8051fcce6008fc5ffd88559c.jpg)  
C.i

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/69808eef3abf40d1a763a28e28196cde6821bd8c6cd42d9681ab2c8747a8f0f3.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/46484eb5fd8381d625f8cba2485f953472521718e2328515810068ad7382ec48.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/c8fd02d1d1dcb64090d5c64f777d1f7611d4b16c7fdd3b9a86d1e01a92ea8327.jpg)  
B  
Maze Controller: Touch screen

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/98d79db169fb031e5dcd784d796f6608d2d0f0bcc3766651ca1f8ac49807e1bf.jpg)  
Figure 5: Scaling up to more tasks and diverse neural and behavioral recording conditions. (A) Random target task from Makin et al. included in training of P0Y0-1 and (B) Maze task from NLB heldout for transfer testing. In (C) decoding accuracy for the single-session (gray) and the P0Y0-1 model (blue). (D) PCA projection of the learned session embeddings.

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/bea1a3592b781bf07ec14facc18494e1b99f86b2d4cb6b8bee6c1bc07aabbada.jpg)  
C.ii

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/f686ce0c76ae0feed9b77e309e8f029ebae85cb3318ccc5da26e926aa982048c.jpg)  
D

Even in light of the high amounts of variability across these different datasets, POYO-1 provides consistent improvements over the single-session models (Figure 5C). When tested on a number of different transfer tasks (Tables 2, 3), we again find that the unit identification and finetuning approaches provide effective strategies for adapting our pretrained model to new datasets. We obtain notable performance on the NLB-Maze, where we find that we obtain a  $R^2$  of 0.9329 with only unit identification remapping, an almost  $4\%$  improvement over the unit identification result for our POYO-mp pretrained model, suggesting that we cover more of the task space with POYO-1.

When comparing the POYO-1 model with POYO-mp model, it is clear that both methods have their strengths. POYO-mp excels on the datasets sourced from the same lab, with 0.8788 on RT sessions compared to POYO-1's 0.8664. On the other hand, both models exhibit great transfer capabilities, with POYO-1 having the edge especially when using unit identification, indicating its ability to generalize better across diverse experimental conditions. This flexibility and scalability make these methods promising tools for future research in analyzing neural data from diverse sources.

Visualizing the session embedding space. We visualized the learned task embeddings to see if the model learns relationships between sessions seen during training (Figure 5D), even though it was not explicitly trained with this information. This analysis revealed clusters corresponding to different data sources and tasks, suggesting that our model has not only learned to identify patterns within each session but also recognized overarching structures across sessions. In particular, we find that the datasets collected in the Miller Lab (C,M,J) used to train the POYO-mp model are mapped into similar regions of the session latent space, and (I and L) sessions are mapped to their own distinct clusters.

# 4 Related Work

Transformer architectures for time-series data. Transformers have emerged as a powerful model for processing time-series data due to their ability to capture long-range dependencies [33, 34]. The key to their success lies in the self-attention mechanism [14], which allows the model to weigh the importance of each time step in the input sequence when producing an output. A typical approach in applying transformers to time-series data involves discretizing the continuous time domain into discrete bins [34], and treating the binned data as a sequence of tokens. Each bin is then linearly projected into a high-dimensional embedding, which is input to the transformer model. The Perceiver framework [18, 13] moves away from the idea of patches, by directly processing the input bytes, using cross-attention layers to reduce the complexity of attention. In addition to regular timeseries, there has been interest in applying transformers to model irregular timeseries including event stream and point process data [35, 36, 37]. However, many of these models work on univariate event streams and when they extend to multivariate cases, they assume fixed and known input channels.

Transformers applied to neural data. With the recent advances in transformers for sequence modeling in many different time-series, transformers have also recently found successful applications in building representations of neural population activity [31, 32, 38]. In these models, the spiking activity is first binned and then the estimated bin counts are tokenized. In the neural data transformer (NDT) model [31], the firing rates of all neurons in the population are embedded jointly in one token (time step or bin). In the embedded interaction transformer (EIT) [39], neurons are considered independently in one stage of processing and at a population level in a second stage, and thus the whole dataset is tokenized over both neurons and time. In the spatiotemporal (STNDT) model [38], two different tokenizations are also considered, one in space and one in time and two representations are learned jointly for both tokenization. In all cases, binned data are used and the models are trained on a single session and fixed set of neurons.

Multi-session training and alignment. The idea of fitting a model to multiple sessions has been explored in previous work [40, 41, 42], but build on the assumption that these sessions are recorded from the same subject in the same brain region (and same chronic implant), and assume that the subject is engaging in a single task with stereotyped structure. To our knowledge, we are the first to show that training not only across subjects but on data from different sources, is possible. A large number of these works do not have a mechanism for training jointly on many sessions at once, but rather propose post-training alignment-based approaches for transferring across recording days, a model trained on one session [43, 23, 44, 12, 45, 46]. LFADS [40] can be trained on multi-day sessions, but requires an initialization of the alignment matrix for each session, and has only been demonstrated during a single task in the same subject. AutoLFADS [30] extends the LFADS framework with Population Based Training [47] to perform hyperparameter tuning, but has not been demonstrated for multi-session alignment.

# 5 Discussion

In this paper, we introduce a novel framework for training transformers on large multi-session neural activity datasets. To tackle the challenges of training on such large heterogeneous sources, we introduce a novel spike-level tokenization scheme and architecture that enables the model to learn from populations with varying numbers of neurons. We show that training a single unified model on multiple recordings is possible, and find that it leads to improved decoding performance. Finally, we build two large pretrained models (POYO-1, POYO-mp) that can be efficiently fine-tuned on new datasets, and make them available as a resource to the community.

In contrast to models trained on a single dataset, the pretrained models that we have developed provide a potential way to compare and contrast datasets, and also understand common motifs of activity and dynamics that may be shared across different sessions and individuals. Thus, it will be critical to develop tools to probe the patterns and motifs learned by such models and characterize the neural mechanisms underlying different tasks and computations. In particular, we look to understand how spike tokens are grouped across different latent tokens and how the dynamics of the population are modeled in this latent space. Additionally, our proposed unit embedding space allows us to map units into a high-dimensional space; thus understanding how unit projections are organized might help reveal the similarities between different neurons and the nature of their interactions. Similarly, we can analyse the session embeddings to glean insights into inter-session and across-animal differences.

Our work shows how pretraining on diverse data, including datasets from animals performing different tasks and across different laboratories, can all help to improve our ability to decode from novel and unseen neural datasets. Already, our results demonstrate the positive effect of scale for neural data analysis. However, to scale this approach further and integrate even more diverse brain regions and tasks, it will be critical to move toward a self-supervised objective. Thus, our current architecture and multi-session framework could be also extended to self-supervised tasks like generative next event prediction or masked modeling to allow for even larger datasets to be ingested.

This framework has the potential to advance neuroscience research in several ways. By enabling the development of large pretrained models that can be fine-tuned for various downstream tasks, the framework can accelerate progress in brain-machine interfaces (BMIs) and disease modeling applications. The ability to quickly and effectively decode neural activity from diverse datasets and modalities can have significant implications for improving our understanding of the brain and developing new therapeutic interventions.

# Acknowledgements

We would like to thank: Patrick Mineault for providing a lot of great feedback on the work, and Jingyun Xiao for helping to run baselines for NLB. This project was supported by NIH award 1R01EB029852-01, NSF award IIS-2146072 as well as generous gifts from the Alfred Sloan Foundation (ED), the McKnight Foundation (ED), and the CIFAR Azrieli Global Scholars Program (ED). BAR acknowledges support from NSERC (Discovery Grant: RGPIN-2020-05105; Discovery Accelerator Supplement: RGPAS-2020-00031; Arthur B. McDonald Fellowship: 566355-2022) and CIFAR (Canada AI Chair; Learning in Machine and Brains Fellowship). MGP acknowledges support the Fonds de recherche du Quebec Santé (Grant: Chereurs-boursiers en intelligence artificielle). GL acknowledges support from the Canada CIFAR AI Chair program, the Canada Research Chair for Neural Computation and Interfacing, and NSERC Discovery grant RGPIN-2018-04821.

# References

[1] A. Radford, K. Narasimhan, T. Salimans, I. Sutskever, et al., “Improving language understanding by generative pre-training,” 2018. 1  
[2] A. Chowdhery, S. Narang, J. Devlin, M. Bosma, G. Mishra, A. Roberts, P. Barham, H. W. Chung, C. Sutton, S. Gehrmann, et al., “Palm: Scaling language modeling with pathways,” arXiv preprint arXiv:2204.02311, 2022. 1  
[3] M. Dehghani, J. Djolonga, B. Mustafa, P. Padlewski, J. Heek, J. Gilmer, A. Steiner, M. Caron, R. Geirhos, I. Alabdulmohsin, et al., "Scaling vision transformers to 22 billion parameters," arXiv preprint arXiv:2302.05442, 2023. 1, 2  
[4] A. Radford, J. W. Kim, T. Xu, G. Brockman, C. McLeavey, and I. Sutskever, "Robust speech recognition via large-scale weak supervision," arXiv preprint arXiv:2212.04356, 2022. 1  
[5] R. Bommasani, D. A. Hudson, E. Adeli, R. Altman, S. Arora, S. von Arx, M. S. Bernstein, J. Bohg, A. Bosselut, E. Brunskill, et al., “On the opportunities and risks of foundation models,” arXiv preprint arXiv:2108.07258, 2021. 1  
[6] J. Kaplan, S. McCandlish, T. Henighan, T. B. Brown, B. Chess, R. Child, S. Gray, A. Radford, J. Wu, and D. Amodei, "Scaling laws for neural language models," arXiv preprint arXiv:2001.08361, 2020. 1  
[7] A. E. Urai, B. Doiron, A. M. Leifer, and A. K. Churchland, "Large-scale neural recordings call for new insights to link brain and behavior," Nature neuroscience, vol. 25, no. 1, pp. 11-19, 2022. 1  
[8] C. Hurwitz, N. Kudryashova, A. Onken, and M. H. Hennig, "Building population models for large-scale neural recordings: Opportunities and pitfalls," Current Opinion in Neurobiology, vol. 70, pp. 64-73, 2021. Computational Neuroscience. 1  
[9] M. Dabagia, K. P. Kording, and E. L. Dyer, "Aligning latent representations of neural activity," Nature Biomedical Engineering, pp. 1-7, 2022. 1, 2  
[10] C. Pandarinath, K. C. Ames, A. A. Russo, A. Farshchian, L. E. Miller, E. L. Dyer, and J. C. Kao, “Latent factors and dynamics in motor cortex and their application to brain-machine interfaces,” Journal of Neuroscience, vol. 38, no. 44, pp. 9390–9401, 2018. 1, 5, 16  
[11] W. M. Grill, S. E. Norman, and R. V. Bellamkonda, "Implanted neural interfaces: biochallenges and engineered solutions," Annual review of biomedical engineering, vol. 11, pp. 1-24, 2009. 2  
[12] J. Jude, M. Perich, L. Miller, and M. Hennig, “Robust alignment of cross-session recordings of neural population activity by behaviour via unsupervised domain adaptation,” in Proceedings of the 39th International Conference on Machine Learning (K. Chaudhuri, S. Jegelka, L. Song, C. Szepesvari, G. Niu, and S. Sabato, eds.), vol. 162 of Proceedings of Machine Learning Research, pp. 10462–10475, PMLR, 17–23 Jul 2022. 2, 10  
[13] A. Jaegle, S. Borgeaud, J.-B. Alayrac, C. Doersch, C. Ionescu, D. Ding, S. Koppula, D. Zoran, A. Brock, E. Shelhamer, et al., “Perceiver io: A general architecture for structured inputs & outputs,” arXiv preprint arXiv:2107.14795, 2021. 2, 9, 15  
[14] A. Vaswani, N. Shazeer, N. Parmar, J. Uszkoreit, L. Jones, A. N. Gomez, L. Kaiser, and I. Polosukhin, "Attention is all you need," Advances in neural information processing systems, vol. 30, 2017. 2, 9

[15] T. Brown, B. Mann, N. Ryder, M. Subbiah, J. D. Kaplan, P. Dhariwal, A. Neelakantan, P. Shyam, G. Sastry, A. Askell, et al., "Language models are few-shot learners," Advances in neural information processing systems, vol. 33, pp. 1877-1901, 2020. 2, 16  
[16] H. G. Rey, C. Pedreira, and R. Q. Quiroga, “Past, present and future of spike sorting techniques,” Brain research bulletin, vol. 119, pp. 106-117, 2015. 2  
[17] M. Pachitariu, N. A. Steinmetz, S. N. Kadir, M. Carandini, and K. D. Harris, "Fast and accurate spike sorting of high-channel count probes with kilosort," Advances in neural information processing systems, vol. 29, 2016. 2  
[18] A. Jaegle, F. Gimeno, A. Brock, O. Vinyals, A. Zisserman, and J. Carreira, “Perceiver: General perception with iterative attention,” in International conference on machine learning, pp. 4651–4664, PMLR, 2021. 4, 9, 14  
[19] J. Su, Y. Lu, S. Pan, A. Murtadha, B. Wen, and Y. Liu, “Roformer: Enhanced transformer with rotary position embedding,” arXiv preprint arXiv:2104.09864, 2021. 4, 14  
[20] M. G. Perich, J. A. Gallego, and L. E. Miller, “A neural population mechanism for rapid learning,” Neuron, vol. 100, no. 4, pp. 964–976, 2018. 5, 6, 16, 17  
[21] M. G. Perich and L. E. Miller, "Altered tuning in primary motor cortex does not account for behavioral adaptation during force field learning," Experimental brain research, vol. 235, no. 9, pp. 2689-2704, 2017. 5, 17  
[22] J. I. Glaser, M. G. Perich, P. Ramkumar, L. E. Miller, and K. P. Kording, "Population coding of conditional probability distributions in dorsal premotor cortex," Nature communications, vol. 9, no. 1, p. 1788, 2018. 5, 17  
[23] J. A. Gallego, M. G. Perich, R. H. Chowdhury, S. A. Solla, and L. E. Miller, "Long-term stability of cortical population dynamics underlying consistent behavior," Nature neuroscience, vol. 23, no. 2, pp. 260-270, 2020. 5, 10, 17  
[24] M. M. Churchland, J. P. Cunningham, M. T. Kaufman, J. D. Foster, P. Nuyujukian, S. I. Ryu, and K. V. Shenoy, “Neural population dynamics during reaching,” Nature, vol. 487, no. 7405, pp. 51–56, 2012. 5, 18  
[25] J. G. Makin, J. E. O'Doherty, M. M. Cardoso, and P. N. Sabes, "Superior arm-movement decoding from cortex with a new, unsupervised-learning algorithm," Journal of neural engineering, vol. 15, no. 2, p. 026010, 2018. 5, 18  
[26] R. D. Flint, E. W. Lindberg, L. R. Jordan, L. E. Miller, and M. W. Slutzky, "Accurate decoding of reaching movements from field potentials in the absence of spikes," Journal of neural engineering, vol. 9, no. 4, p. 046006, 2012. 5, 18  
[27] F. Pei, J. Ye, D. Zoltowski, A. Wu, R. H. Chowdhury, H. Sohn, J. E. O'Doherty, K. V. Shenoy, M. T. Kaufman, M. Churchland, et al., "Neural latents benchmark'21: evaluating latent variable models of neural population activity," arXiv preprint arXiv:2109.04463, 2021. 5, 8, 16, 18  
[28] Y. You, J. Li, S. Reddi, J. Hseu, S. Kumar, S. Bhojanapalli, X. Song, J. Demmel, K. Keutzer, and C.-J. Hsieh, "Large batch optimization for deep learning: Training bert in 76 minutes," arXiv preprint arXiv:1904.00962, 2019. 6, 15  
[29] J. I. Glaser, A. S. Benjamin, R. H. Chowdhury, M. G. Perich, L. E. Miller, and K. P. Kording, "Machine learning for neural decoding," *Eneuro*, vol. 7, no. 4, 2020. 6, 18  
[30] M. R. Keshtkaran, A. R. Sedler, R. H. Chowdhury, R. Tandon, D. Basrai, S. L. Nguyen, H. Sohn, M. Jazayeri, L. E. Miller, and C. Pandarinath, “A large-scale neural network training framework for generalized estimation of single-trial population dynamics,” Nature Methods, pp. 1–6, 2022. 8, 10, 19  
[31] J. Ye and C. Pandarinath, “Representation learning for neural population activity with neural data transformers,” arXiv preprint arXiv:2108.01210, 2021. 8, 10  
[32] R. Liu, M. Azabou, M. Dabagia, J. Xiao, and E. Dyer, "Seeing the forest and the tree: Building representations of both individual and collective dynamics with transformers," Advances in Neural Information Processing Systems, vol. 35, pp. 2377-2391, 2022. 8, 10  
[33] G. Zerveas, S. Jayaraman, D. Patel, A. Bhamidipaty, and C. Eickhoff, "A transformer-based framework for multivariate time series representation learning," in Proceedings of the 27th ACM SIGKDD Conference on Knowledge Discovery & Data Mining, pp. 2114-2124, 2021. 9

[34] Y. Nie, N. H. Nguyen, P. Sinthong, and J. Kalagnanam, "A time series is worth 64 words: Long-term forecasting with transformers," in International Conference on Learning Representations, 2023. 9  
[35] X. Shou, T. Gao, D. Subramanian, D. Bhattacharjya, and K. Bennett, "Influence-aware attention for multivariate temporal point processes," in 2nd Conference on Causal Learning and Reasoning, 2023. 9  
[36] X. Shou, T. Gao, S. Subramaniam, D. Bhattacharjya, and K. Bennett, "Concurrent multi-label prediction in event streams," in AAAI Conference on Artificial Intelligence, 2023. 9  
[37] S. Zuo, H. Jiang, Z. Li, T. Zhao, and H. Zha, "Transformer hawkes process," in International conference on machine learning, pp. 11692-11702, PMLR, 2020. 9  
[38] T. Le and E. Shlizerman, "Stndt: Modeling neural population activity with a spatiotemporal transformer," arXiv preprint arXiv:2206.04727, 2022. 10  
[39] R. Liu, M. Azabou, M. Dabagia, C.-H. Lin, M. Gheshlaghi Azar, K. Hengen, M. Valko, and E. Dyer, "Drop, swap, and generate: A self-supervised approach for generating neural activity," Advances in neural information processing systems, vol. 34, pp. 10587-10599, 2021. 10  
[40] C. Pandarinath, D. J. O'Shea, J. Collins, R. Jozefowicz, S. D. Stavisky, J. C. Kao, E. M. Trautmann, M. T. Kaufman, S. I. Ryu, L. R. Hochberg, et al., "Inferring single-trial neural population dynamics using sequential auto-encoders," Nature methods, vol. 15, no. 10, pp. 805–815, 2018. 10  
[41] A. Farshchian, J. A. Gallego, J. P. Cohen, Y. Bengio, L. E. Miller, and S. A. Solla, "Adversarial domain adaptation for stable brain-machine interfaces," in International Conference on Learning Representations, 2019. 10  
[42] B. M. Karpowicz, Y. H. Ali, L. N. Wimalasena, A. R. Sedler, M. R. Keshtkaran, K. Bodkin, X. Ma, L. E. Miller, and C. Pandarinath, "Stabilizing brain-computer interfaces through alignment of latent dynamics," bioRxiv, pp. 2022–04, 2022. 10  
[43] E. L. Dyer, M. Gheshlaghi Azar, M. G. Perich, H. L. Fernandes, S. Naufel, L. E. Miller, and K. P. Kording, “A cryptography-based approach for movement decoding,” Nature biomedical engineering, vol. 1, no. 12, pp. 967–976, 2017. 10  
[44] A. D. Degenhart, W. E. Bishop, E. R. Oby, E. C. Tyler-Kabara, S. M. Chase, A. P. Batista, and B. M. Yu, "Stabilization of a brain-computer interface via the alignment of low-dimensional spaces of neural activity," Nature biomedical engineering, vol. 4, no. 7, pp. 672-685, 2020. 10  
[45] X. Ma, F. Rizzoglio, K. L. Bodkin, E. Perreault, L. E. Miller, and A. Kennedy, "Using adversarial networks to extend brain computer interface decoding accuracy over time," eLife, vol. 12, p. e84296, aug 2023. 10  
[46] M. Safaie, J. C. Chang, J. Park, L. E. Miller, J. T. Dudman, M. G. Perich, and J. A. Gallego, “Preserved neural population dynamics across animals performing similar behaviour,” bioRxiv, 2022. 10  
[47] M. Jaderberg, V. Dalibard, S. Osindero, W. M. Czarnecki, J. Donahue, A. Razavi, O. Vinyals, T. Green, I. Dunning, K. Simonyan, et al., "Population based training of neural networks," arXiv preprint arXiv:1711.09846, 2017. 10  
[48] M. Azabou, M. G. Azar, R. Liu, C.-H. Lin, E. C. Johnson, K. Bhaskaran-Nair, M. Dabagia, B. Avila-Pires, L. Kitchell, K. B. Hengen, W. Gray-Roncal, M. Valko, and E. L. Dyer, "Mine your own view: Self-supervised learning through across-sample prediction," arXiv preprint arXiv:2102.10106, 2021. 16  
[49] H. Banville, O. Chehab, A. Hyvarinen, D. Engemann, and A. Gramfort, “Uncovering the structure of clinical EEG signals with self-supervised learning,” Journal of Neural Engineering, 2020. 16

# Appendix

# A Additional Model Details

# A.1 Rotary position encoding

Rotary Position Embeddings (RoPE) are used to incorporate relative positional information into transformer models in a memory and compute efficient manner[19]. Unlike absolute position embeddings which are added or appended to the input embeddings, these are directly incorporated in the attention mechanism.

First, we define a  $2 \times 2$  rotation matrix  $\mathbf{R}_{2 \times 2}(t,T)$  for a given timestamp  $t$  and time-period  $T$ :

$$
\mathbf {R} _ {2 \times 2} (t, T) = \left[ \begin{array}{c c} \cos (2 \pi t / T) & - \sin (2 \pi t / T) \\ \sin (2 \pi t / T) & \cos (2 \pi t / T) \end{array} \right]
$$

$\mathbf{R}_{2\times 2}(t,T)$  provides a time/positional encoding with a time period  $T$ . Intuitively, the sinusoidal values in this rotation matrix can help the model learn and distinguish variations in timestamps at a timescale  $T$ .

Given the head dimension of the attention block  $D$ , we create a  $D \times D$  rotary embedding matrix  $\mathbf{R}(t)$  for a timestamp  $t$  by constructing a block-diagonal matrix of rotation matrices  $\mathbf{R}_{2 \times 2}$ , where the time-periods are varied logarithmically between  $T_{min}$  and  $T_{max}$

$$
\mathbf {R} (t) = \left[ \begin{array}{c c c c} \mathbf {R} _ {2 \times 2} (t, T _ {0}) & 0 & \dots & 0 \\ 0 & \mathbf {R} _ {2 \times 2} (t, T _ {1}) & \dots & 0 \\ \vdots & \vdots & \ddots & \vdots \\ 0 & 0 & \dots & \mathbf {R} _ {2 \times 2} (t, T _ {\frac {D}{2} - 1}) \end{array} \right]
$$

Given  $D$ ,  $T_{min}$ , and  $T_{max}$ , we generate  $T_{i}$  by the following equation:

$$
T _ {i} = T _ {m i n} \left(\frac {T _ {m a x}}{T _ {m i n}}\right) ^ {2 i / D}
$$

In our models,  $T_{min}$  and  $T_{max}$  were set to 1ms and 4s respectively.

This rotation matrix is incorporated into the attention mechanism by replacing the attention score calculation with the following equation:

$$
\mathbf {a} _ {i j} = \mathrm {s o f t m a x} \big (\left(\mathbf {R} (t _ {i}) \mathbf {q} _ {i}\right) ^ {T} \left(\mathbf {R} (t _ {j}) \mathbf {k} _ {j}\right) \big)
$$

Since  $\mathbf{R}(t_i)^T\mathbf{R}(t_j) = \mathbf{R}(t_j - t_i)$ , the attention score  $\mathbf{a}_{ij}$  depends only on the relative timing between the query and key tokens. This is what makes RoPE relative in nature.

What is explained above has been introduced in [19], and use successfully in many models [18]. In our experiments, we found an interesting extension of RoPE. In addition to incorporating RoPE in calculating the attention scores, we also incorporate it in the weighted-summation of values inside the attention mechanism. We do this to encode the relative timing between values and queries in the output of the attention block. A direct, but computationally inefficient, way of doing so would be:

$$
\mathbf {z} _ {j} \gets \mathbf {z} _ {j} + \sum_ {i} \mathbf {a} _ {i j} \mathbf {R} (t _ {i} - t _ {j}) \mathbf {v} _ {i}
$$

This is inefficient since it requires us to explicitly compute  $\mathbf{R}(t_i - t_j)$  for all  $N^2$  values of  $(t_i - t_j)$ . We use the fact that  $\mathbf{R}(t_i - t_j)$  can be factorized as  $\mathbf{R}(-t_j)\mathbf{R}(t_i)$  to reach the following, much more efficient, implementation:

$$
\mathbf {z} _ {j} \gets \mathbf {z} _ {j} + \mathbf {R} (- t _ {j}) \sum_ {i} \mathbf {a} _ {i j} \mathbf {R} (t _ {i}) \mathbf {v} _ {i}
$$

That is, we first apply rotation matrices  $\mathbf{R}(t_i)$  to all values  $\mathbf{v}_i$  before passing them to as inputs to the attention block. Then we apply the rotation matrices  $\mathbf{R}(-t_j)$  to its outputs.

This value-rotation mechanism captures relative-timing information more explicitly in the output of the attention block, allowing the feedforward network to take advantage of timing information. In the absence of this mechanism, the only way timing information is added to the latent tokens is through the attention scores. We observed in early experiments that our model performed better with value-rotation enabled for the input cross-attention and all self-attention layers.

As discovered in the Perceiver framework [13], we observed an improvement in performance upon rotating only half of the head dimensions. That is, half of the  $\mathbf{R}_{2\times 2}$  matrices in  $\mathbf{R}$  were replaced by  $2\times 2$  identity matrices.

# A.2 Time-based context window

We consider an arbitrary window of time  $[t, t + T]$ , meaning that we do not use the trial structure when training our model. In our experiments, we set  $T$  equal to 1 second. At inference time, we use a sliding window of step  $500\mathrm{ms}$  and average the predicted output in overlapping segments.

In language models, and more generally transformer-based models, the context window is defined with respect to the number of tokens. The neural data modality is a bit more complex, as the number of spikes scales with the number of units: Across multiple datasets, we record a variable number of units, ranging from tens of units to hundreds of units. Defining the context window with respect to number of tokens will result in a variable time duration, long for small populations and short for larger ones. Our context window is defined with respect to time (fixed to 1s), each sequence will have a variable number of tokens  $(M)$ . When creating batches, we pad to the largest sequence in the batch, and appropriately use an attention mask in the first cross-attention layer. GPU hardware is optimized to process fixed-size tensors, to make computation more efficient, we introduce a distributed training load balancing mechanism, which deals with variable-length input sequences (Appendix A.4.4).

# A.3 Further details on tokenization

Delimiters. When extracting the spike data in a window of time  $[t, t + T]$ , we include delimiters for each unit, indicating to the model that we are tuning into the activity of that unit between times  $t$  and  $t + T$ . This choice is important because: 1) we are using relative position encoding, so the beginning or the end of the window is not clear, and 2) our tokenization only captures activity and not inactivity. If we consider a unit that is inhibited and does not fire in that window of time, the model would be unaware of the presence of that unit, unless we add [START] and [END] tokens. We learn two embedding vectors for these delimiters  $\mathbf{x}_{start}$  and  $\mathbf{x}_{end}$ . For each unit in the population, we add these two tokens with embedding equal to the sum of the delimiter embedding and the unit embedding, and assign each token timestamps  $t$  and  $t + T$  respectively.

Latent tokens. Recall that we divide the latent tokens into groups of  $n$  and spread each group uniformly over the context window. Specifically, we use a total of 256 latent tokens and divide them into groups of 8, this means that there will be 32 tokens that share the same timestamp. We experiment with weight-sharing, where we set the learned latent tokens in the same group to have the same weights  $(\mathbf{e}_0,\dots ,\mathbf{e}_{31}$  in Fig 1). This means that tokens in the same group (size 8) will have the same embedding  $\mathbf{z}_{0,i} = \mathbf{e}_{(i\mod 32)}$ , but different timestamps  $(t_0^l,\ldots ,t_7^l$  in Fig 1). We believe this is a reasonable inductive-bias to architecturally enforce since, intuitively, we want all sets of latent tokens that share a timestamp to query the spike tokens in the exact same manner, just with a different timestamps. These tokens will evolve independently once the information is pulled from the input space (after the first cross-attention).

# A.4 Training details

The model is trained using the LAMB optimizer [28] with weight decay. The learning rate is held constant, then decayed towards the end of training (last  $25\%$  of epochs), using a cosine decay schedule. Single-session models are trained on a single GPU with a batch size of 128 while large models are trained with 8 GPUs with a total batch size of 1400. Note that we didn't see any benefits in increasing the batch size when training single-session models.

# A.4.1 Compute

The large models are trained on a machine with an AMD EPYC 7452 32-Core Processor and 8 Nvidia A40 GPUs (48Gb memory), POY0-mp was trained for 2 days, and POY0-1 was trained for 5 days (both for a total of 400 epochs). Single-session models are trained with a single Nvidia GeForce RTX 3090 GPU, and take less than an hour to train. Finetuning models is also done with a single GPU. Unit identification converges very quickly and takes less than a minute on a single GPU or a few minutes on the CPU.

# A.4.2 Data augmentation

Previous work [48, 49] explores the use of augmentations when training neural population models. In our experiments, we use the unit dropout augmentation which randomly samples a subset of the population. We set a minimum population size of 30 for this augmentation to ensure that it is not too destructive (note that our model is still trained with any number of units, this limit is only imposed for the augmentation). We did not explore the use of other augmentations, but believe it could be a promising direction to further improve the capabilities of the model.

# A.4.3 Loss

We train our model using a mean-squared error loss over the hand velocity sequence. We normalize the velocity data using z-scoring at the lab level, this means that all velocity data in datasets from the same lab is rescaled using the same scalar.

Dealing with variable sampling rate. When training on mixtures of datasets from multiple labs, any given batch will contain behavior sequences that have different sampling rates. In a window of 1s, some sequence will have more timepoints over which we will evaluate the MSE compared to other sequences. To avoid the over-representation of samples that simply have a high sampling rate, we evaluate the error on a randomly sampled 100 timepoints (these points are randomly sampled at each pass).

Weight in training mix. While behavior during random target tasks can be more complex and noisy, behavior during center-out reaching tasks is more structured, the monkey usually gets a preparation phase, where the movement can be planned [20]. The latter task has been studied extensively for that reason. Knowing that neural activity is very salient during center-out reaching, we increase the weight of the prediction loss during the reaching segments by a factor of 5. The idea of over-weighing samples of "good quality" is not novel and is commonly used when training language models [15].

# A.4.4 Load Balancing

We distribute our training over multiple GPUs. Note that, in our experiments, the input sequence length  $(M)$  can vary anywhere between 1k and 20k tokens. Because of the variability in the length of the input sequences, we distribute sequences that have close length to same GPU node.

We now provide further details on our load balancing strategy:

- Each GPU node has a local batch size. A GPU that is assigned large sequences will have a smaller local batch size than one that is assigned shorter sequences.  
- We create a number of data buckets equal to the number of GPUs. Each bucket  $i$  is assigned sequences that are of length  $M \in [M_{min}^{i}, M_{max}^{i}]$ , and a local batch size  $B_{i}$ .  
- We select these parameters in such a way that we effectively utilize all available compute capacity, and minimize the amount of padding used.

# A.5 Evaluation Details

During training, we train on any 1s segment of the recording, but at evaluation we report the decoding performance using the same evaluation strategy used in previous work [27, 10]: for center-out reaching datasets, we report the decoding score during the reaching movement (only when the trial is completed successfully), for random target datasets that are trialized (hold period followed by 3/4 random reaches), we report the decoding score during the reaching as well, and finally for all other continuous random target datasets, we report the decoding score for all segments. Note that none of the segments used for testing are seen during training.

Midline  
Churchland, et al.  
Monkey Je (Left M1)  
Makin et al. Monkey I (Right M1 & S1)  
Flint, et al. Monkey Mi (Right M1)  
Figure 6: Diversity of neural recordings used to train P0Y0. We visualized the array locations for all of the datasets used in our current study. P0Y0-mp is trained on recordings from PMD and M1 (CL, CR, M, Ja) and P0Y0-1 is trained on recordings from (CL, CR, M, Ja, I, L, Mi) spanning PMD, M1, and S1 across both hemispheres and in seven animals.  
![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/a4872b50e5301cd96f38383ee08f453db0e3cb16fc81174b2538e90fdb83f548.jpg)  
Monkey  $C_L$  (Left M1 & PMd)  
Monkey  $C_R$  (Right M1)  
Perich, et al. Monkey M (Left M1 & PMd)  
Monkey Ja (Left M1)  
Monkey T (Left PMd)  
Monkey N (Left M1)  
(estimated locations) Monkey L (Left M1 & S1)

# A.6 Fine-tuning Details

When finetuning the model, we perform gradual unfreezing of the weights. For the first few steps, we optimize the unit embeddings and the session embedding only (unit identification) and then unfreeze the rest of the weights. We use the LAMB optimizer with batch size 128, learning rate  $10^{-4}$  and weight decay  $10^{-4}$ . We use the exact same hyper parameters and finetuning process for all experiments we report. This strongly suggests that our method is general, and easy to adapt to new data, without the need for expert neural network training knowledge, or expensive hyperparameter search.

# B Datasets

To train and evaluate our framework, we curated a large number of open and publicly available datasets that represent a range of neural and behavioral recording platforms.

# B.1 Datasets used for training

Datasets used to train POYO-mp. To build our first large-scale model (POYO-mp), we acquired 100 sessions of unique recordings from three non-human primates performing two different movement tasks that were previously studied in four publications [21, 22, 20, 23]. In all of these datasets, a nonhuman primate is seated in a primate chair and executes movements using a custom 2-D planar manipulandum to control a cursor on a computer screen. They performed one of two tasks within a session.

- Center-out Task (CO): They performed a standard center-out reaching task involving eight outer targets arranged around a circle with a radius of  $8\mathrm{cm}$ . The monkeys were required to move to the center target, wait for a variable hold period, and then move to one of the outer targets upon receiving an auditory go cue. The task aimed to study neural activity during movement planning, preparation, and execution.  
- Random Target Task (RT): The setup is similar, the targets are not arranged around a circle but are randomly placed. The monkeys were required to move between 4 targets upon receiving an auditory go cue.

After extensive training, the monkeys were implanted with chronic multi-electrode arrays in the primary motor cortex (M1) and the dorsal premotor cortex (PMd). Neural activity was recorded using

a Blackrock Cerebus system, and the data was manually processed offline to identify single neurons. To ensure only independent channels were included, steps were taken to identify and disable potential candidates with high crosstalk and to exclude cells with a high percentage of coincident spikes.

Datasets used to train the multi-lab, multi-session model (POYO-1). When training POYO-1, we acquire more data as shown in Table 1, adding all of the datasets outlined from Churchland et al., [24], Makin et al., [25], and Flint et al., [26]. We still hold out the 12 sessions from Monkey T, 2 sessions from Monkey C, and the two Neural Latents Benchmark (NLB) [27] datasets from training.

As depicted in Figure 5, instead of using a manipulandum like in the previous experiments, these new datasets use a touch screen and have different sampling rates for their behavioral outputs. In addition, in the Churchland, et al. datasets, they use threshold crossing based processing rather than applying spike sorting to identify single units. We refer the reader to the listed publications for more details about how these datasets were collected.

We would like to reiterate that there are major differences in the way the datasets were collected. Yet, in spite of this variability, it is important that our method works without having to standardize the datasets across sites further and apply specialized techniques to one dataset but not other. Thus we did not attempt to homogenize or standardize the data. The only processing that we perform is on the behavior to clip outliers in the behavior based upon times of high acceleration. We use a simple threshold heuristic to avoid training on periods with extremely high acceleration.

This means that:

1. We do not filter units based on a presence ratio, or reject multi-units.  
2. We do not re-apply the same spike sorting algorithm on all datasets, and use the data as is. In [24], the spiking events obtained through threshold crossings (i.e. all units are multi-units), and in [25], we have both threshold crossing units and spike sorted isolated single units, and we use both. Each algorithm used in each lab was tuned differently, but we consider this a good example of diversity that a general model needs to deal with.  
3. We do not resample or process the velocity timeseries.

Minimizing the amount of processing needed to integrate new datasets into our model is key for more easily scaling to more datasets, and also providing an accessible model that the community at large can use out of the box, without having to adapt to a specific standard.

# B.2 Datasets for evaluation and fine-tuning

In addition to holding out  $20\%$  of the data from each session, we hold out all sessions from Monkey T (6 CO, 6 RT). We also use two datasets from the Neural Latents Benchmark [27], MC-Maze and RTT. The Maze dataset consists of recordings from primary motor and dorsal premotor cortices of a monkey performing reaches with instructed delays to visually presented targets while avoiding the boundaries of a virtual maze. This dataset offers a variety of behavioral configurations, with each configuration using a different combination of target position, number of virtual barriers, and barrier positions, resulting in a variety of straight and curved reach trajectories. With thousands of trials, the Maze dataset allows for a rich investigation into the structure of population activity, while its instructed delay paradigm enables a clear separation of neural processes related to preparation and execution. On the other hand, the RTT dataset introduces different modeling challenges, as it contains continuous, point-to-point reaches that start and end in various locations, have highly variable lengths, and few repetitions. We report the performance of our models on the same segments of data used to evaluate models in the NLB benchmark.

# C Additional Results

# C.1 Comparison with single-session baselines

In our comparisons in Table 2, we compared POYO against existing baseline models that are commonly used for neural decoding [29]. In particular, we applied a Wiener Filter (WF), Feed Forward Network (MLP), and a Gated Recurrent Unit (GRU). These models predict the behavior at each timestamp  $t$  given a history window of neural activity  $[t - T, t]$ . For the NLB datasets, we also compare with

Auto-LFADS [30], an unsupervised approach that can be used to obtain single trial smoothed rate estimates for a population of neurons before applying a linear layer on top of the inferred rates to obtain an estimate of the behavior. While this model isn't designed for decoding per se, it is frequently used for denoising for BMI decoding applications.

For the NLB, we use a 5 ms binning of the neural activity for training models and for evaluation of the behavioral output as this is the finest resolution used in the benchmark. For the rest of the MP datasets, we use a 10 ms binning rate for the neural data and behavior as this corresponds to the behavior sampling rate for these datasets.

The hyperparameters we used for training our single-session POYO model can be found in Table 4.

<table><tr><td>Hyperparameter</td><td>Value</td></tr><tr><td>Embedding Dimension</td><td>128</td></tr><tr><td>Head Dimension</td><td>64</td></tr><tr><td>Number of Latents</td><td>128</td></tr><tr><td>Depth</td><td>6</td></tr><tr><td>Number of Heads</td><td>8</td></tr><tr><td>FFN Dropout</td><td>0.3</td></tr><tr><td>Linear Dropout</td><td>0.3</td></tr><tr><td>Attention Dropout</td><td>0.3</td></tr><tr><td>Weight Decay</td><td>1e-4</td></tr><tr><td>Learning Rate</td><td>4e-3</td></tr><tr><td>Batch Size</td><td>128</td></tr></table>

# C.2 Robustness of Unit-identification

Unit-identification, introduced in Section 2.5, can be seen as an approach for identifying units from a new dataset. To evaluate the robustness of this process, we ran unit-identification on a session that was already seen during pre-training. We test whether finetuning on this "new" set of units, will map them close to their true embedding (found during pre-training). We use our largest model, POYO-1, start with randomly initialized unit embeddings and run unit-identification.

We perform this experiment on two different animals. In Figure 7, we show the evolution of unit-embeddings during training. To compare the newly calibrated set of units with its pre-trained version, we normalize the unit-embeddings and report the cosine similarity averaged over the set of units. Note that normalization is done because POYO's first cross-attention layer applies layer norm to these embeddings. We also report the "unit identification accuracy" which we define as the ratio of tuned unit embeddings that have their true unit embedding as their nearest neighbor. Results for these experiments are present in Table 5.

Table 4: Hyperparameters used for training all POYO single-session models  

<table><tr><td>Dataset</td><td>Num of Units</td><td>Unit-Id Accuracy</td><td>Unit-Id Cosine-Similarity</td></tr><tr><td>Monkey C, CO, 2013/10/03</td><td>73</td><td>1.000</td><td>0.845</td></tr><tr><td>Monkey M, CO, 2014/02/03</td><td>116</td><td>0.966</td><td>0.802</td></tr></table>

Table 5: Unit re-identification results. Cosine-similarity measure is averaged over all units in a dataset. Accuracy is measured for 1-nearest-neighbor classifier.

Overall, this analysis suggests that the unit-identification approach is robust and reliable for identifying units. We believe that understanding the functional similarities of units that are mapped close to each other in the unit embedding space will be an interesting avenue for future work.

# C.3 Hyperparameter sensitivity

When initially training the single-session models, we selected a subset of datasets (out of the 100 sessions) and performed a random hyperparameter search and selected the set of hyperparameters with the best performance on the validation set. These experiments quickly revealed that the model was very stable to a wide range of hyperparameters. In Figure 8, we report some examples of this for

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/4ef028917214270c88739257f4b255fa5f2af3e16ac5b7b6e0c5c6075c3843e6.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/83d8289032dfe429b35d3b0378ac2bbfe9690992b3f4449b7fdbc2aaf6538444.jpg)  
Monkey M, CO 2014/02/03

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/11a1ed112e0038a4b9367f351758e95424bb35e45f7d8e8f83cc1bed731914d4.jpg)

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/91deddf1f9e1ae20de96e9306b2bae50ba545c27db1208cb79547f6f5f7d8852.jpg)  
Figure 7: Evolution of the unit embeddings with unit-identification on sessions from two different animals. From left to right, the finetuned embeddings (orange) are visualized at 10, 100, and 400 epochs, relative to their true embedding in the pre-trained model (blue).

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/1dd1fafe9fe87d1a023605ab4bd596d5b4da0890c5124d5e76c5beaef096d754.jpg)  
Monkey C, CO 2013/10/03

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/b9b0d10795cd8ba54eb1422823410a9ce1735cb08c0f74ff878da47893cbced2.jpg)

two sessions. We perform 300 runs for each session, then report the average performance for each hyperparameter.

Given these findings, we selected the best set of hyperparameters for the subset and used the same parameters when training all of the 100 single-session models that we study in Figure 2.

![](https://cdn-mineru.openxlab.org.cn/result/2025-12-05/ff055019-694c-4831-9716-92053f0e3e14/150f98cb085a18f5208ce820bc4cd15afaf71d8de5e2fdbbf0e85bdd320eb34d.jpg)  
Figure 8: Single-session model performance for a wide range of values for different hyperparameters. The  $R^2$  score is reported on the validation sets for both datasets.