# ChiliEdgeNet: A Lightweight CNN-Transformer Hybrid for On-Device Chili Pepper Disease Recognition

**Keywords:** plant disease diagnosis, lightweight model, edge deployment, CNN-Transformer hybrid, explainable AI.

## Abstract

Early plant-disease diagnosis is crucial for crop protection, yet high-accuracy deep models are usually too heavy for the resource-constrained edge devices farmers actually use. Building on the lightweight RTR_Lite_MobileNet, this paper proposes **ChiliEdgeNet**, a compact CNN-Transformer hybrid that replaces the tail of a truncated MobileNetV2 backbone with a small Transformer block integrating three parameter-efficient LLM techniques: 2D rotary position embedding (2D-RoPE), grouped-query attention (GQA), and RMSNorm. With only 835,188 parameters (about 3.3 MB, ~19% fewer than the original), the model runs fully offline on a CPU at 22.9 ms per image while attaining 98.93% mean accuracy (SD 0.27) over three seeds on a field-collected chili pepper dataset, best run 99.20%, leading a common-protocol reproduction of 27 configurations from 15 recent studies. A transparently reported two-level ablation shows that on this near-saturated dataset the improvement is best attributed to the overall redesign rather than any single block. Two XAI techniques from independent mechanism families confirm the model attends to genuine disease regions, and it is far more accurate and about 92 times faster than a general-purpose vision LLM, supporting practical on-device deployment.

## 1. Introduction

Chili pepper diseases substantially reduce crop yield, and farmers need a diagnostic tool that runs directly on an edge device: simultaneously lightweight and accurate, two goals that usually conflict.

Lightweight convolutional networks address the size constraint but, being purely local, struggle with relationships between distant leaf regions; vision transformers capture such global relations but are typically heavier. Hybrid CNN-Transformer designs compromise, yet most prior work reports single-seed accuracy without variance-controlled ablation, multi-technique interpretability, or a quantitative comparison against a multimodal foundation model.

Motivated by this gap, this work starts from RTR_Lite_MobileNet [5], which augments MobileNetV2 [16] with attention blocks, and proposes **ChiliEdgeNet**, a sub-one-million-parameter CNN-Transformer hybrid integrating three parameter-efficient LLM techniques (2D-RoPE, GQA, RMSNorm). The main contributions are:

- **ChiliEdgeNet**, a deployable hybrid that runs fully offline on CPU at 22.9 ms/image (3.3 MB), reaching 98.93% mean accuracy over three seeds (best 99.20%) with only 835,188 parameters (~19% fewer than [5]) and ranking first among 27 reproduced SOTA configurations.
- We release **ChiliEdge-DS**, a field-collected chili pepper disease dataset from southern Vietnam (5 classes, 2,461 images, fixed train/val/test split; see Section 3.1), publicly available on Kaggle [23].
- A variance-controlled protocol (same two scenarios, three seeds for the proposed model) plus a **two-level ablation** (inference-time knockout vs. retrain-from-scratch) that, reported transparently, attributes the +0.36 pp gain to the overall redesign rather than any single block.
- Two independent-mechanism XAI techniques (Grad-CAM, Attention Rollout) and a zero-shot comparison against a general-purpose multimodal LLM (Gemini) validate the model: it attends to correct symptom regions and outperforms the LLM 99.00% vs. 78.67% at ~92× the speed.

## 2. Related Work

Efforts to bring plant-disease diagnosis to resource-constrained devices follow four directions the proposed model inherits: (1) **lightweight CNNs** with efficient attention (e.g., triplet attention [17]), limited to local reasoning; (2) **vision transformers**, global but heavier; (3) **hybrid CNN-Transformer** models [13], [2]; and (4) **broad comparative** studies across CNN/ViT families [11]. The proposed model pushes the hybrid direction further: parameters stay below one million via early backbone truncation and three parameter-efficient LLM techniques, plus a rigorous evaluation protocol usually omitted elsewhere.

## 3. Proposed Method

### 3.1. Dataset

The self-collected dataset, named **ChiliEdge-DS**, comprises leaf and fruit images of five classes: `anthracnose`, `healthy`, `leaf_curl`, `leaf_spot`, and `yellow_leaf`, field-collected in southern Vietnam, pre-split into `train`/`val`/`test` (1,597 / 491 / 373 images; 2,461 total) and preserved throughout so results reflect generalization to unseen data. Images were photographed against a white background to make the diseased region stand out, at a very high native resolution (~12,000×9,000 pixels) later resized to 300×300; the dataset is publicly released on Kaggle [23].

### 3.2. Architecture: ChiliEdgeNet

MobileNetV2 mainly learns local features, since convolution has a limited receptive field, whereas several chili symptoms (leaf curl, yellowing) spread across the whole leaf and need relations between distant regions, motivating a small Transformer block on top of the CNN features. To avoid extra parameters, the backbone is truncated early, keeping only up to the 14x14-feature-map block; its 196 grid cells feed the Transformer as image tokens. The original CNN attention blocks (triplet attention [17], a spatial-attention residual block) are kept to filter features beforehand.

The block follows the Vision Transformer paradigm (196 cells as image tokens, end-to-end trained, **no actual language model**), differing from a vanilla ViT only in **three parameter-efficient LLM techniques**: **2D-RoPE**, which rotates query/key vectors by a coordinate-dependent angle per grid axis to encode 2D position with no learned parameters [18]; **grouped-query attention (GQA)**, where four query heads share two key/value heads, cutting attention-layer parameters with almost no accuracy loss [19]; and **RMSNorm**, replacing LayerNorm's mean-subtraction/shift terms with a lighter, more stable normalization for shallow networks [20]. The Transformer uses embedding dimension 128, one layer, MLP expansion ratio 2, and dropout 0.1; the final model has only 835,188 parameters, about 19% fewer than the original.

### 3.3. Evaluation Metrics

We report top-1 accuracy, macro-averaged F1 and recall (averaged over the five classes so minority classes weigh equally), and total parameter count.

## 4. Experiments and Results

### 4.1. Setup

Experiments run on a Kaggle Notebook (NVIDIA Tesla T4 GPUs) in PyTorch, training each model under two scenarios: **baseline** (Resize, ToTensor, Normalize) and **augmented** (rotation, color jitter, horizontal flip, affine); validation/test are never augmented. Inputs are resized to 224x224; the proposed model trains for 40 epochs at batch size 32 with cross-entropy loss (label smoothing 0.05), a linear-warmup-then-cosine schedule, and discriminative learning rates (1e-4 for the pretrained backbone, 1e-3 for the new blocks). The proposed model is run over **three seeds** (mean ± SD); reproduced baselines use a single run under the same protocol. In all cases the best validation checkpoint is reloaded before test evaluation.

### 4.2. Comparison with SOTA Models

Under a variance-controlled comparison, the proposed model reaches 98.93% mean accuracy (SD 0.27; macro-F1 0.9896) in the augmented scenario, best run 99.20% (370/373). Table 1 places it against all 27 configurations from 15 SOTA studies under the same protocol: it ranks first while remaining one of the lightest, a small but consistent +0.36 pp over the already-strong original at about 19% fewer parameters. Because the baselines are reproduced single-run and not re-tuned for this dataset, Table 1 reflects competitiveness under a shared protocol rather than a definitive ranking of the architectures.

**Table 1. Two-scenario accuracy, macro-F1, and parameters on the chili dataset.** *(Row 1 is a 3-seed mean, best run 99.20%; other rows are single-run reproductions under the same protocol; only the top-accuracy variant is kept per model family.)*

| Model | Acc Baseline (%) | Acc Augmented (%) | Macro-F1 (Aug) | Parameters |
|---|---|---|---|---|
| **ChiliEdgeNet** | **98.57** | **98.93** | **0.9896** | **835,188** |
| RTR_Lite_MobileNet [5] | 97.32 | 98.12 | 0.9821 | 1,032,568 |
| GrapeLeafNet [13] | 91.15 | 97.59 | 0.9769 | 5,308,035 |
| PMVT-XS [6] | 82.31 | 96.25 | 0.9644 | 2,367,515 |
| ResNet-50 [11] | 95.98 | 95.71 | 0.9586 | 23,597,957 |
| EfficientNetB0 [11] | 94.37 | 94.37 | 0.9463 | 4,055,976 |
| TrIncNet [3] | 80.70 | 90.62 | 0.9092 | 7,186,661 |
| InceptionV3 + SVM [14] | 93.83 | 90.35 | 0.9069 | 25,112,264 |
| Meta-Ensemble [1] | 88.74 | 88.74 | 0.8908 | 1,252,638 |
| CustomMNetV3L [12] | 87.67 | 86.86 | 0.8639 | 3,275,909 |
| ULEN [8] | 93.03 | 85.52 | 0.8603 | 28,069 |
| MaizeFormerX [2] | 79.89 | 82.04 | 0.8185 | 3,553,061 |
| AlexNet [11] | 85.52 | 77.75 | 0.7747 | 46,767,493 |
| Lite-MDC [7] | 68.10 | 76.68 | 0.7658 | 2,288,965 |
| Baseline CNN [11] | 71.05 | 76.68 | 0.7735 | 51,476,549 |
| ViT [15] | 72.39 | 73.99 | 0.7472 | 50,013,061 |
| MRW-CNN [4] | 74.26 | 73.73 | 0.7377 | 797,413 |
| VGG19 + SVM [14] | 80.97 | 71.05 | 0.7081 | 20,024,384 |
| PDLC-ViT [10] | 74.26 | 70.78 | 0.7054 | 17,547,269 |
| LDI-NET [9] | 70.78 | 68.63 | 0.6839 | 8,798,597 |

<!-- SBS -->
**Error analysis.** On the 373 augmented-scenario test images the model misclassifies only 3 (Fig. 1), all on the visually ambiguous `leaf_spot`/`yellow_leaf`/`leaf_curl` boundary where a human eye also hesitates.

![Figure 1. Confusion matrix of the proposed model on the test set (augmented scenario).](assets/tiny_cm_s2.png)
<!-- /SBS -->

### 4.3. Ablation Study

To identify which component produces the accuracy, the study uses a **two-level** ablation answering two different questions.

**Level 1 - inference-time knockout.** On the *fully trained* model, each block is replaced by an identity mapping and accuracy re-measured on the 373 test images *without retraining*: removing the Tiny Transformer collapses accuracy to 54.16% (−44.77 pp) versus −2.68 pp for Triplet Attention and −0.27 pp for RES_Block, indicating heavy **dependence** but not yet an independent accuracy contribution.

**Level 2 - retrain-ablation (the proper measure).** Each variant is therefore **retrained from scratch** with its block removed, under the same scenario, seed, and epochs (Table 2). The result **differs sharply** from Level 1: all variants land within 367-369/373 correct images, a spread of at most two images inside the noise band — the retrained `full` model itself reaches only 98.66%, so run-to-run variation *exceeds* any inter-variant difference. Removing the Transformer entirely does not reduce accuracy; it is even one image higher (98.93%) at only 719,860 parameters.

**Table 2. Level 2 - retrain-ablation: each variant retrained from scratch (augmented scenario).**

| Variant | Accuracy (%) | Correct/373 | Parameters |
|---|---|---|---|
| Full | 98.66 | 368/373 | 835,188 |
| w/o Tiny Transformer | 98.93 | 369/373 | 719,860 |
| w/o Triplet Attention | 98.39 | 367/373 | 834,888 |
| w/o RES_Block | 98.93 | 369/373 | 834,929 |
| w/o both CNN attention blocks | 98.93 | 369/373 | 834,629 |

Only Level 2 is trustworthy for contribution claims: on this near-saturated dataset no single component's contribution is separable from run-to-run noise, and the retrained pure-CNN variant even edges the full model by one image, a caution that single-run gains on saturated benchmarks may not survive replication. The +0.36 pp over the original is therefore attributed to the **overall redesign** (backbone truncation, the reduce layer, and the training recipe), not any single block. We nonetheless retain the Transformer by design: a global-reasoning pathway at roughly 115K parameters that leaves accuracy unchanged here while offering headroom on harder datasets with non-local symptoms, which we leave for future validation.

## 5. Model Interpretability

### 5.1. Explainable AI

High accuracy alone is not enough to trust a model, which could exploit spurious cues such as background. We cross-check two XAI methods from **independent mechanism families**: **Grad-CAM** (gradient-based, CNN branch) [21] and **Attention Rollout** (attention-based, Transformer block) [22]. Both localize the disease-symptom regions and ignore the background (Figs. 2-3): Grad-CAM highlights diseased tissue, while Attention Rollout concentrates on the leaf/fruit center. Agreement across two mechanistically different methods is evidence the accuracy reflects real disease features, not one technique's artifact.

<!-- IMG2 -->
![Figure 2. Grad-CAM for the five disease classes (top: input; bottom: heatmap overlay). The CNN branch focuses on the diseased tissue and ignores the background.](assets/xai_gradcam.png)

![Figure 3. Attention Rollout of the Tiny Transformer block, attention concentrates on the object center (leaf/fruit), ignoring the background.](assets/xai_attn_rollout.png)
<!-- /IMG2 -->


### 5.2. Comparison with a Vision LLM

As an independent cross-check, a general-purpose multimodal LLM (Gemini 3.1 Flash Lite) classifies the raw images zero-shot; this is a feasibility contrast, not a peer comparison (the LLM is untrained here, the model specialized). On a **300-image sample** (random, fixed seed, class-balanced), the proposed model reaches **99.00% (297/300)** versus **78.67% (236/300)** for the LLM, at about **92× lower latency** (22.9 ms local vs. a 2,117 ms median cloud round-trip; Table 3); its errors concentrate on the `leaf_curl`/`yellow_leaf` boundary the model also finds hardest (§4.2). The specialized model additionally runs offline at near-zero marginal cost with structured five-class outputs, which a cloud LLM cannot offer on-device.

**Table 3. Proposed model versus Gemini 3.1 Flash Lite on a 300-image test sample.**

| System | Accuracy | Latency/image |
|---|---|---|
| **ChiliEdgeNet (local CPU)** | **99.00%** | **22.9 ms** |
| Gemini 3.1 Flash Lite | 78.67% | 2,117 ms (median) |

## 6. Conclusion

This paper proposed ChiliEdgeNet, a sub-one-million-parameter CNN-Transformer hybrid for chili pepper disease recognition that runs fully offline on a CPU (3.3 MB, 22.9 ms/image), attaining leading accuracy (98.93% mean over three seeds; best 99.20%) with about 19% fewer parameters than the original; a transparently reported two-level ablation attributes the gain to the overall redesign rather than any single component. Future work includes cross-crop testing, latency/memory measurement on physical edge hardware after quantization/pruning, and multi-seed ablation on harder datasets where global features may contribute more.

## References

[1] R. Maurya, S. Mahapatra, and L. Rajput, "A lightweight meta-ensemble approach for plant disease detection suitable for IoT-based environments," *IEEE Access*, vol. 12, pp. 28096-28108, 2024. DOI: 10.1109/ACCESS.2024.3367443.

[2] M. M. Rahman et al., "MaizeFormerX: A lightweight vision transformer with cross-scale attention for explainable maize leaf disease diagnosis," *Scientific Reports*, 2026. DOI: 10.1038/s41598-026-44550-0.

[3] P. Gole, P. Bedi, S. Marwaha, M. A. Haque, and C. K. Deb, "TrIncNet: A lightweight vision transformer network for identification of plant diseases," *Frontiers in Plant Science*, vol. 14, art. no. 1221557, 2023. DOI: 10.3389/fpls.2023.1221557.

[4] D. S. Joseph, P. M. Pawar, and K. Chakradeo, "Real-time plant disease dataset development and detection of plant disease using deep learning," *IEEE Access*, vol. 12, pp. 16310-16333, 2024. DOI: 10.1109/ACCESS.2024.3358333.

[5] S. Duhan, P. Gulia, N. S. Gill, and E. Narwal, "RTR_Lite_MobileNetV2: A lightweight and efficient model for plant disease detection and classification," *Current Plant Biology*, vol. 42, art. no. 100459, 2025. DOI: 10.1016/j.cpb.2025.100459.

[6] G. Li, Y. Wang, Q. Zhao, P. Yuan, and B. Chang, "PMVT: A lightweight vision transformer for plant disease identification on mobile devices," *Frontiers in Plant Science*, vol. 14, art. no. 1256773, 2023. DOI: 10.3389/fpls.2023.1256773.

[7] S. Bhagat, M. Kokare, V. Haswani, P. Hambarde, T. Taori, P. H. Ghante, and D. K. Patil, "Advancing real-time plant disease detection: A lightweight deep learning approach and novel dataset for pigeon pea crop," *Smart Agricultural Technology*, vol. 7, art. no. 100408, 2024. DOI: 10.1016/j.atech.2024.100408.

[8] B. Wang, C. Zhang, Y. Li, C. Cao, D. Huang, and Y. Gong, "An ultra-lightweight efficient network for image-based plant disease and pest infection detection," *Precision Agriculture*, vol. 24, pp. 1836-1861, 2023. DOI: 10.1007/s11119-023-10020-0.

[9] B. Yang et al., "A novel plant type, leaf disease and severity identification framework using CNN and transformer with multi-label method," *Scientific Reports*, vol. 14, art. no. 11664, 2024. DOI: 10.1038/s41598-024-62452-x.

[10] S. Hemalatha and J. J. B. Jayachandran, "A multitask learning-based vision transformer for plant disease localization and classification," *International Journal of Computational Intelligence Systems*, vol. 17, art. no. 188, 2024. DOI: 10.1007/s44196-024-00597-3.

[11] U. Mishra, A. Pandey, Logeswari G, and Tamilarasi K, "Deep learning-based disease detection in potato and mango leaves: A comparative study of CNN, AlexNet, ResNet, and EfficientNet," *Scientific Reports*, 2025. DOI: 10.1038/s41598-025-32607-5.

[12] J. Rahaman, P. Paul, A. Chowdhury, and M. Quamruzzaman, "A customized MobileNetV3Large-based deep learning framework for plant disease detection," *Discover Artificial Intelligence*, vol. 6, art. no. 110, 2026. DOI: 10.1007/s44163-025-00733-8.

[13] Karthik, R. Menaka, M. S. Kathiresan, and M. Anirudh, "GrapeLeafNet: A dual-track feature fusion network with Inception-ResNet and Shuffle-Transformer for accurate grape leaf disease identification," *IEEE Access*, vol. 12, pp. 19612-19624, 2024. DOI: 10.1109/ACCESS.2024.3361044.

[14] R. Sujatha, S. Krishnan, J. M. Chatterjee, and A. H. Gandomi, "Advancing plant leaf disease detection integrating machine learning and deep learning," *Scientific Reports*, vol. 15, art. no. 11552, 2025. DOI: 10.1038/s41598-024-72197-2.

[15] M. Ali, S. Mouatassim, M. El Haji, and J. Benhra, "Plant disease detection using vision transformers," *International Journal of Electrical and Computer Engineering (IJECE)*, vol. 15, no. 2, pp. 2334-2344, 2025. DOI: 10.11591/ijece.v15i2.pp2334-2344.

[16] M. Sandler, A. Howard, M. Zhu, A. Zhmoginov, and L.-C. Chen, "MobileNetV2: Inverted residuals and linear bottlenecks," in *Proc. IEEE Conf. Comput. Vis. Pattern Recognit. (CVPR)*, 2018, pp. 4510-4520. DOI: 10.1109/CVPR.2018.00474.

[17] D. Misra, T. Nalamada, A. U. Arasanipalai, and Q. Hou, "Rotate to attend: Convolutional triplet attention module," in *Proc. IEEE Winter Conf. Appl. Comput. Vis. (WACV)*, 2021, pp. 3139-3148. DOI: 10.1109/WACV48630.2021.00318.

[18] J. Su, Y. Lu, S. Pan, A. Murtadha, B. Wen, and Y. Liu, "RoFormer: Enhanced transformer with rotary position embedding," *Neurocomputing*, vol. 568, art. no. 127063, 2024. DOI: 10.1016/j.neucom.2023.127063.

[19] J. Ainslie, J. Lee-Thorp, M. de Jong, Y. Zemlyanskiy, F. Lebron, and S. Sanghai, "GQA: Training generalized multi-query transformer models from multi-head checkpoints," in *Proc. Conf. Empirical Methods Natural Lang. Process. (EMNLP)*, 2023, pp. 4895-4901. DOI: 10.18653/v1/2023.emnlp-main.298.

[20] B. Zhang and R. Sennrich, "Root mean square layer normalization," in *Proc. Adv. Neural Inf. Process. Syst. (NeurIPS)*, 2019. [Online]. Available: https://arxiv.org/abs/1910.07467.

[21] R. R. Selvaraju, M. Cogswell, A. Das, R. Vedantam, D. Parikh, and D. Batra, "Grad-CAM: Visual explanations from deep networks via gradient-based localization," in *Proc. IEEE Int. Conf. Comput. Vis. (ICCV)*, 2017, pp. 618-626. DOI: 10.1109/ICCV.2017.74.

[22] S. Abnar and W. Zuidema, "Quantifying attention flow in transformers," in *Proc. Annu. Meeting Assoc. Comput. Linguistics (ACL)*, 2020, pp. 4190-4197. DOI: 10.18653/v1/2020.acl-main.385.

[23] "ChiliEdge-DS: Chili Pepper Leaf Disease Dataset," Kaggle, 2026. [Online]. Available: https://www.kaggle.com/datasets/tminhhi/ot-21-06.
