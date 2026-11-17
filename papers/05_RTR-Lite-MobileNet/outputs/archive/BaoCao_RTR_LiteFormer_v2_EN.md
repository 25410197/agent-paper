# A Lightweight CNN-Transformer Hybrid Model for Chili Pepper Plant Disease Recognition and Classification

**Keywords:** plant disease diagnosis, lightweight model, MobileNetV2, Transformer, attention mechanism, deep learning, explainable AI (XAI).

## Abstract

Early diagnosis of plant disease is critical for crop protection, yet high-accuracy deep learning models are often too heavy to deploy on resource-constrained devices. Consequently, lightweight models have become a leading trend for plant disease diagnosis and crop protection, particularly for applications running directly on edge devices. Building on the lightweight RTR_Lite_MobileNet model (Duhan et al., 2025), this study first reproduces the original architecture and then proposes a variant, **RTR-LiteFormer-Tiny**, which replaces the tail of MobileNetV2 with a compact Transformer block integrating RoPE-2D, Grouped-Query Attention, and RMSNorm. With only 835,188 parameters - about 19% fewer than the original - the proposed model attains a mean accuracy of 98.93% over three seeds (standard deviation 0.27; best single run 99.20%) on a self-collected chili pepper disease dataset, ranking first among 27 configurations reproduced from 15 recent studies under an identical two-scenario protocol. The result is backed by a rigorous evaluation pipeline: two-level ablation that isolates each component's contribution, eight XAI techniques spanning four mechanism families that confirm decisions rely on genuine disease regions rather than spurious background, and a reproducible quantitative comparison against a multimodal LLM (Gemini), which the specialized model outperforms in both accuracy and speed within the task's scope.

## 1. Introduction

Disease in chili pepper plants is a major cause of yield and quality loss. In real farming conditions, growers need a fast diagnostic tool that can run directly on a phone or an edge device without relying on a powerful server. This requirement leads to a familiar but hard problem: the model must be both light and accurate - two objectives that usually conflict, since shrinking the parameter count tends to reduce accuracy.

The starting point of this work is RTR_Lite_MobileNet (full name in the original paper: *RTR_Lite_MobileNetV2*), published by Duhan et al. in 2025 in *Current Plant Biology*. It is a very compact model (about one million parameters) that achieves strong accuracy by attaching attention blocks to a MobileNetV2 backbone. This model is reproduced on a self-collected chili disease image dataset, after which a new variant - named **RTR-LiteFormer-Tiny** - is proposed, aiming to push accuracy higher without inflating the parameter count. This report presents the full process: dataset description, the architecture of both models, the experimental setup, comparative results, and model interpretation via XAI techniques.

This study comprises the following main components:

1. **Reproduction and verification** of RTR_Lite_MobileNet on an independent chili pepper disease dataset, establishing a reliable reference baseline.
2. **A proposed hybrid architecture, RTR-LiteFormer-Tiny** - replacing the tail of MobileNetV2 with a small Transformer block that integrates 2D-RoPE, Grouped-Query Attention, and RMSNorm - achieving leading accuracy with under one million parameters (about 19% fewer than the original model). Ablation analysis (Section 7.4) shows that, on the chili dataset, the Transformer block's role is to **keep the model compact without degrading quality**, rather than being the source of the accuracy gain.
3. **A broad comparative evaluation** against 27 model configurations from 15 state-of-the-art studies on the same dataset and the same two-scenario protocol, demonstrating that the proposed model is simultaneously the lightest and the most accurate.
4. **Model interpretation using eight XAI techniques** (spanning four distinct mechanism families) to verify the transparency of the classification decisions - an aspect often neglected in studies that report accuracy alone.
5. **A reproducible, quantitative comparison against an independent multimodal LLM (Gemini)** on both disease-region localization and classification, showing that a specialized lightweight model still outperforms a general-purpose LLM in accuracy and speed within the scope of this task.

## 2. Related Work


Efforts to bring plant disease diagnosis onto resource-constrained devices can be grouped into four directions, and the proposed model inherits and combines all four.

**1) Lightweight CNNs for plant disease.** The most common direction is to compress classical CNN backbones. The original model of this study - RTR_Lite_MobileNet (Duhan et al., 2025) [05] - attaches attention blocks (SENet, ECA, Triplet Attention) onto MobileNetV2 to achieve high accuracy with about one million parameters. In the same spirit, Rahaman et al. [12] customize MobileNetV3-Large, Gong et al. [08] propose an "ultralightweight" network for disease and pest detection, while [07] (real-time pigeon pea) and [01] (meta-ensemble for IoT environments) optimize for edge inference. Common thread: light but purely convolutional, so the limited local receptive field constrains the ability to capture global relationships between distant leaf regions.

**2) Vision Transformers (ViT) for plant disease.** To address exactly this weakness, several studies adopt vision Transformers. PMVT [06] and TrIncNet [03] are lightweight ViT/hybrid models aimed at mobile devices; Ali et al. [15] survey pure ViTs for disease classification; [10] uses a multitask ViT for both localization and classification of diseased regions. However, even these "lightweight" ViTs are typically substantially heavier than the lightweight-CNN group (e.g., PMVT-XS at ~2.37M parameters in Table 4 of this report), owing to the inherent cost of global self-attention layers.

**3) Hybrid CNN-Transformer architectures.** More recently, combining CNNs (efficient local feature extraction) with Transformers (global relationship modeling) has emerged as a middle ground. GrapeLeafNet [13] fuses Inception-ResNet with a Shuffle-Transformer; [09] combines CNN and Transformer for multi-label classification; MaizeFormerX [02] is a lightweight ViT with multi-scale attention that also emphasizes interpretability. The model proposed here belongs to this same direction but pushes two limits further: (i) a total parameter count **under one million** - considerably lighter than the hybrid models above (GrapeLeafNet ~5.3M) - achieved by truncating the MobileNetV2 backbone early and by using three parameter-efficient techniques borrowed from modern LLMs (2D-RoPE, Grouped-Query Attention, RMSNorm); and (ii) an accompanying rigorous evaluation protocol.

**4) CNN/ViT comparisons and ensemble learning.** Finally, some studies focus on broad cross-family comparisons: Mishra et al. [11] compare CNN, AlexNet, ResNet, and EfficientNet; Sujatha et al. [14] combine classical machine learning with deep learning; [04] contributes a dataset and a real-time detection pipeline. This report inherits that comparative spirit by reproducing and evaluating 27 configurations from 15 studies on the **same chili dataset** and the **same two-scenario protocol** (Table 4).

Most of the works above report a single-seed accuracy figure and rarely include variance-controlled ablation analysis, verification via multiple XAI techniques, or a quantitative comparison against a multimodal foundation model. The contribution of this study therefore lies in two places: an **ultra-lightweight hybrid model (under one million parameters)** achieving leading accuracy on the chili dataset, and a **rigorous evaluation protocol** (multi-seed mean ± std, two-level ablation, eight XAI techniques, and a reproducible comparison against a vision LLM) - an aspect that is often skipped but is decisive for the credibility of a near-saturated result.

## 3. Dataset

The dataset consists of leaf and fruit images from five chili pepper disease classes: `anthracnose`, `healthy`, `leaf_curl`, `leaf_spot`, and `yellow_leaf`, collected in the field in Nhuan Duc commune, former Cu Chi district, Ho Chi Minh City. The data was already split into `train`, `val`, and `test` folders; this split was preserved throughout the study - never re-shuffled or re-cut - so that the results genuinely reflect the model's generalization ability on unseen data.

Regarding the acquisition process, images were captured against a **white background** to highlight the diseased leaf/fruit region, at a very high original resolution (approximately **12,000×9,000 pixels**), then **resized to 300×300** when the dataset was packaged. In the training pipeline, images are further resized to **224×224** before being fed to the model (see Section 6).

The dataset totals **2,461 images**, split approximately **65% train / 20% val / 15% test**. The detailed per-class, per-split distribution is shown in the table below.

**Table 1. Image distribution by class and split.**

| Class | Train | Val | Test | Total |
|---|---:|---:|---:|---:|
| `anthracnose` | 264 | 81 | 62 | 407 |
| `healthy` | 334 | 102 | 78 | 514 |
| `leaf_curl` | 328 | 104 | 82 | 514 |
| `leaf_spot` | 326 | 101 | 76 | 503 |
| `yellow_leaf` | 345 | 103 | 75 | 523 |
| **Total** | **1,597** | **491** | **373** | **2,461** |

The dataset is relatively balanced: in the `train` split, the largest class (`yellow_leaf`, 345) is only **1.31×** the smallest class (`anthracnose`, 264) - below the 1.5 threshold. Nevertheless, the notebook retains an automatic imbalance check: if the ratio between the largest and smallest class exceeds 1.5, `compute_class_weight` automatically generates class weights that are passed into the loss function. This mechanism is not triggered on the current data but allows the notebook to be reused on other datasets without manual edits.

## 4. Original Model: RTR_Lite_MobileNet (Duhan et al., 2025)

The original model uses an ImageNet-pretrained MobileNetV2 as its backbone, enhanced with two main components. The first is the **RES_Block**, which combines a modified SENet variant (using both average- and max-pooling when computing channel weights) with an ECA (Efficient Channel Attention) module, wrapped in a residual shortcut connection. The second is **Triplet Attention** - a mechanism that computes cross-dimension interactions between spatial and channel dimensions via permutation operations, capturing cross-relationships between position and features without adding many parameters.

When reproduced and evaluated on the chili dataset, the original model achieves 97.32% accuracy in the non-augmented scenario and 98.12% with augmentation, using 1,032,568 parameters. Compared with the other models reproduced and compiled in the combined results table (27 configurations from 15 papers), this is already the leading figure - surpassing much heavier architectures such as ResNet-50 (95.71%) or InceptionV3 + SVM (90.35%). Precisely because the original model is already very strong, improving it is a genuine challenge rather than clearing an easy bar.

## 5. Proposed Model: RTR-LiteFormer-Tiny

The improvement idea stems from one observation: MobileNetV2 mainly learns local features because the convolutional receptive field is limited, whereas many chili disease symptoms are spread across the whole leaf (leaf curl, yellowing), requiring the model to capture relationships between distant regions. Transformers are well suited to exactly this kind of global relationship, so a small Transformer block is attached on top of the CNN's feature output.

To avoid increasing the parameter count, the MobileNetV2 backbone is truncated early - kept only up to the block that outputs a 14×14 feature map - and all 196 grid cells are fed into the Transformer as 196 tokens. The original model's CNN attention blocks (RES_Block, spatial attention gate) are retained to filter features before they enter the Transformer.

The Transformer component is designed exactly in the spirit of the Vision Transformer (ViT): the 196 feature-grid cells on the 14×14 map produced by the CNN are treated as 196 image "tokens" and fed directly into the Transformer, and the entire model (CNN + Transformer) is trained end-to-end directly on images with a CrossEntropy loss, like an ordinary classifier - there is no step that pre-builds a "token matrix" detached from training, and each token is simply an already feature-extracted image region, not a language token; there is no text tokenizer and no vocabulary. The only difference from a vanilla ViT lies inside the Transformer block, where three architectural design techniques currently common in modern LLMs are applied to reduce parameters and improve computational efficiency - the model itself does not contain and never calls any actual LLM:

- **2D-RoPE (two-dimensional Rotary Position Embedding):** instead of adding a position vector, RoPE rotates the query and key vectors by an angle that depends on coordinates, applied separately to the vertical and horizontal axes of the 14×14 grid. This encodes the two-dimensional position of each image region without any additional learned parameters.
- **Grouped-Query Attention (GQA):** uses 4 query heads but only 2 key/value heads, i.e., every two query heads share one key-value pair. Compared with full multi-head attention, GQA reduces the parameters and memory footprint of the attention layer with almost no accuracy loss.
- **RMSNorm:** replaces LayerNorm with root-mean-square normalization, dropping the mean-subtraction step and the shift parameter, making it lighter and more stable in shallow networks.

The Transformer block uses an embedding dimension of 128, a depth of 1 layer, an MLP expansion ratio of 2, and a dropout of 0.1. Compressing down to 64 dimensions was tried to make the model even lighter, but accuracy dropped noticeably; keeping 128 dimensions preserves nearly all of the CNN's features while the total parameter count stays under one million. The final RTR-LiteFormer-Tiny has only **835,188 parameters** - almost 200 thousand fewer than the original model, a reduction of about 19%.

The "supplementing global features" motivation above is a **design hypothesis**. On the chili dataset, already near saturation, the ablation analysis in Section 7.4 shows that the Transformer block's individual contribution to accuracy falls within the noise band; the block's confirmed role is therefore to **keep the model under one million parameters without degrading quality**, while the potential value of global features remains to be verified on harder datasets.

## 6. Experimental Setup

All experiments are implemented in PyTorch, with input images at 224×224 and a batch size of 32. A fixed seed (42) is set for every random source, and cuDNN deterministic mode is enabled so that repeated runs are reproducible. The proposed model is trained for 40 epochs - more than the 30 used in the original paper, since a lightweight network typically needs additional time to converge stably.

The learning rate is split into two groups: the pretrained backbone uses a small rate of 1e-4 for gentle fine-tuning, while the new blocks (Transformer, classification head) use 1e-3. A linear warmup schedule is applied over the first 10% of epochs, followed by cosine decay, combined with label smoothing of 0.05. These are all tricks that do not increase the parameter count but help reduce overfitting and add a few percentage points of accuracy. The loss function is CrossEntropy (with class weights when needed). During training, the best weights by `val` accuracy are always checkpointed, and at the end of training the best checkpoint is reloaded before evaluation on `test` - evaluation is never performed on the final-epoch weights.

Following the fair-comparison requirement, each model is run under two scenarios. **Scenario 1 (Baseline)** applies only Resize, ToTensor, and Normalize, with no augmentation whatsoever during training. **Scenario 2 (Augmented)** adds four augmentation groups: random rotation within ±30°, color jitter, horizontal flip, and an affine transform combining translation, scaling, and shear. The `val` and `test` sets in both scenarios remain unaugmented, so that the measurement itself is not confounded.

### 6.1. Evaluation Metrics

Because this is a multi-class problem with data that is not perfectly balanced, the study relies not only on accuracy but also on four supporting metrics, computed from the four fundamental per-class quantities: True Positive (TP), True Negative (TN), False Positive (FP), and False Negative (FN).

$$\text{Accuracy} = \frac{TP + TN}{TP + TN + FP + FN}$$

$$\text{Precision} = \frac{TP}{TP + FP},\quad\quad\text{Recall} = \frac{TP}{TP + FN}$$

$$\text{F1-score} = 2 \cdot \frac{\text{Precision} \cdot \text{Recall}}{\text{Precision} + \text{Recall}}$$

For the multi-class setting, Precision, Recall, and F1 are averaged using the **macro** scheme - computed per class and then arithmetically averaged, so that every class contributes equally regardless of image count, preventing majority classes from dominating minority ones. In addition, the confusion matrix is used to examine exactly which class is confused with which.

### 6.2. Summary of Hyperparameters and Experimental Environment

For reproducibility, all hyperparameters of both models are consolidated in the table below.

**Table 2. Training hyperparameters (original model vs. proposed model).**

| Hyperparameter | RTR_Lite_MobileNet (original) | RTR-LiteFormer-Tiny (proposed) |
|---|---|---|
| Framework | PyTorch | PyTorch |
| Image size | 224 × 224 | 224 × 224 |
| Batch size | 32 | 32 |
| Epochs | 30 | 40 |
| Optimizer | Adam | Adam |
| Learning rate | 1e-3 (single group) | 1e-4 (backbone) · 1e-3 (new blocks) |
| LR schedule | StepLR ×0.9 every 5 epochs | Linear warmup (first 10% of epochs) then cosine decay |
| Label smoothing | - | 0.05 |
| Weight decay | 0 (Adam default) | 0 (Adam default) |
| Loss function | CrossEntropy (+ class weights when imbalanced) | CrossEntropy (+ class weights when imbalanced) |
| Backbone | MobileNetV2 (ImageNet1K_V1), keeps `features[1:16]` | MobileNetV2 (ImageNet1K_V1), truncated early at `features[1:15]` |
| CNN attention blocks | RES_Block (SENet+ECA) + Triplet Attention | RES_Block + Triplet Attention (retained before the Transformer) |
| Transformer block | - | embed_dim 128 · depth 1 · heads 4 · kv_heads 2 (GQA) · mlp_ratio 2.0 · 2D-RoPE (base 100) · RMSNorm |
| Dropout | 0.2 (classification head) | 0.1 (Transformer) · 0.2 (classification head) |
| Total parameters | 1,032,568 | 835,188 |
| Seed | 42 | 42 |
| GPU determinism | `cudnn.deterministic=True`, `benchmark=False` | `cudnn.deterministic=True`, `benchmark=False` |
| Seeds evaluated | 3 (42, 1, 2), reported as mean ± std | 3 (42, 1, 2), reported as mean ± std |

**Experimental environment.** All experiments were run on a **Kaggle Notebook** with a **2× NVIDIA Tesla T4** accelerator (16 GB per GPU), implemented in **PyTorch** (with `torchvision`, `torchinfo`; XAI libraries: `pytorch-grad-cam`, `captum`, `lime`, `scikit-learn`). Data loading uses `num_workers=4, pin_memory=True`; training and inference were run on a single GPU, and latency was measured on CPU (batch = 1). The quantitative comparison with Gemini (Sections 8.9-8.10) calls the real API via a script, separate from the training environment.

## 7. Results and Comparison

### 7.1. Proposed Model vs. Original Model

The table below directly compares both models on the same dataset and the same evaluation protocol.

**Table 3. Proposed model vs. original model.**

| Model | Scenario | Accuracy | Recall (Macro) | F1 (Macro) | Parameters |
|---|---|---|---|---|---|
| RTR_Lite_MobileNet (original) | Baseline | 98.48% ± 0.56 | 0.9853 ± 0.0055 | 0.9854 ± 0.0053 | 1,032,568 |
| RTR_Lite_MobileNet (original) | Augmented | 98.57% ± 0.15 | 0.9862 ± 0.0017 | 0.9863 ± 0.0015 | 1,032,568 |
| **RTR-LiteFormer-Tiny (proposed)** | Baseline | **98.57% ± 0.41** | **0.9859 ± 0.0040** | **0.9859 ± 0.0040** | **835,188** |
| **RTR-LiteFormer-Tiny (proposed)** | Augmented | **98.93% ± 0.27** | **0.9896 ± 0.0027** | **0.9896 ± 0.0025** | **835,188** |

> **How to read Table 3.** Both models report mean ± std over 3 seeds (42, 1, 2). An earlier single run of the original model (97.32%/98.12%, the figures used in Table 4) fell below its own true 3-seed mean (98.48%/98.57%). The proposed model's best single run reaches **99.20%** (370/373) in *both* scenarios; Section 8 and the Gemini comparison specifically use the **Scenario 1 (baseline) checkpoint**, not the augmented one - both scenarios hitting 99.20% is a numerical coincidence, not shared weights.

Macro-precision (≈0.992 in both scenarios, computed from the confusion matrix) tracks Recall/F1 closely, confirming the model is balanced across classes rather than trading one off for another; it is omitted as a separate column in Table 3 to avoid redundancy.

Under this variance-controlled comparison, the proposed model matches the original model's accuracy while using **~19% fewer parameters** (835,188 vs. 1,032,568). In the augmented scenario it is consistently ahead by **+0.36 pp** on average (+0.27/+0.27/+0.54 pp per seed; paired *t*-test *p* ≈ 0.03 one-tailed, ≈ 0.06 two-tailed - a small, marginal effect with overlapping mean ± std bands). Per the ablation in Section 7.4, this gain traces to the **overall redesign** (backbone cut point, `reduce` layer, training recipe) rather than the Transformer block itself, whose confirmed value is keeping the model compact. Augmentation itself adds little (+0.36 pp, within the run-to-run noise band): the best runs of both scenarios reach 99.20% (370/373), differing only in which 3 images are missed.

### 7.2. Position on the Combined Results Table

To establish an objective basis for evaluation, the study does not stop at comparing against the original model; it also reproduces and re-runs 27 model configurations drawn from 15 different SOTA papers, all on *the same chili dataset* and *the same two-scenario protocol*. All results are compiled and presented in full in Table 4 below (sorted by augmented-scenario accuracy, descending).

**Important note on reading Table 4.** The 27 comparison figures are **results reproduced in this study** following each paper's architectural description - **not the authors' original figures** on their own datasets. Since every model shares *the same procedure and budget* (no per-architecture tuning), large networks such as ResNet-50, ViT, or VGG19 likely fall short of their true peak performance; Table 4 is therefore a **fair comparison under identical reproduction conditions**, not an absolute ranking, and the "outperforms X, Y, Z" remarks below should be read within that scope. It should also be read with one caveat about row 1 vs. row 2: row 1 (proposed) reports the **3-seed mean** (98.93%), while row 2 (original model) and the rest are **single runs** - and that single run of the original model (98.12%) sits **below its own true 3-seed mean** (98.57%, standard deviation 0.15; Table 3). So the 0.81-pp gap visible here (98.93% vs. 98.12%) is larger than the true, seed-controlled gap in Table 3 (98.93% vs. 98.57% - only **0.36 pp**, at a marginal significance level); **0.36 pp is the figure to cite** for the improvement over the original model, not the 0.81 pp read directly off this table.

**Table 4. Proposed model vs. 27 configurations from 15 SOTA papers (on the same chili dataset).** *(Row 1 is the proposed model; the remaining 27 rows, numbered 2-28, are the comparison configurations - row 2 being the original model from paper [05]. Row 1 alone reports the **3-seed mean** (best single run: 99.20%); all other rows are a single reproduction run - see the reading caveats above.)*

| # | Model | Paper | Acc (Baseline) | Acc (Augmented) | F1 (Augmented) | Parameters |
|---|---|---|---|---|---|---|
| 1 | **RTR-LiteFormer-Tiny** | 05 (proposed) | 98.57% | **98.93%** | 0.9896 | 835,188 |
| 2 | RTR_Lite_MobileNet | 05 (original) | 97.32% | 98.12% | 0.9821 | 1,032,568 |
| 3 | GrapeLeafNet | 13 | 91.15% | 97.59% | 0.9769 | 5,308,035 |
| 4 | PMVT-XS | 06 | 82.31% | 96.25% | 0.9644 | 2,367,515 |
| 5 | ResNet-50 | 11 | 95.98% | 95.71% | 0.9586 | 23,597,957 |
| 6 | EfficientNetB0 | 11 | 94.37% | 94.37% | 0.9463 | 4,055,976 |
| 7 | TrIncNet | 03 | 80.70% | 90.62% | 0.9092 | 7,186,661 |
| 8 | InceptionV3 + SVM | 14 | 93.83% | 90.35% | 0.9069 | 25,112,264 |
| 9 | Meta-Ensemble | 01 | 88.74% | 88.74% | 0.8908 | 1,252,638 |
| 10 | CustomMobileNetV3Large | 12 | 87.67% | 86.86% | 0.8639 | 3,275,909 |
| 11 | ULEN | 08 | 93.03% | 85.52% | 0.8603 | 28,069 |
| 12 | MaizeFormerX | 02 | 79.89% | 82.04% | 0.8185 | 3,553,061 |
| 13 | InceptionV3 + RF | 14 | 86.86% | 81.77% | 0.8223 | 25,112,264 |
| 14 | InceptionV3 + kNN | 14 | 89.28% | 78.28% | 0.7900 | 25,112,264 |
| 15 | AlexNet | 11 | 85.52% | 77.75% | 0.7747 | 46,767,493 |
| 16 | Lite-MDC | 07 | 68.10% | 76.68% | 0.7658 | 2,288,965 |
| 17 | Baseline CNN | 11 | 71.05% | 76.68% | 0.7735 | 51,476,549 |
| 18 | ViT | 15 | 72.39% | 73.99% | 0.7472 | 50,013,061 |
| 19 | MRW-CNN | 04 | 74.26% | 73.73% | 0.7377 | 797,413 |
| 20 | VGG19 + SVM | 14 | 80.97% | 71.05% | 0.7081 | 20,024,384 |
| 21 | PDLC-ViT | 10 | 74.26% | 70.78% | 0.7054 | 17,547,269 |
| 22 | LDI-NET | 09 | 70.78% | 68.63% | 0.6839 | 8,798,597 |
| 23 | InceptionV3 + AdaBoost | 14 | 76.94% | 68.63% | 0.6976 | 25,112,264 |
| 24 | InceptionV3 + DT | 14 | 78.28% | 61.93% | 0.6364 | 25,112,264 |
| 25 | VGG19 + DT | 14 | 60.32% | 52.82% | 0.5410 | 20,024,384 |
| 26 | VGG19 + RF | 14 | 76.68% | 52.28% | 0.5081 | 20,024,384 |
| 27 | VGG19 + AdaBoost | 14 | 62.73% | 50.67% | 0.5257 | 20,024,384 |
| 28 | VGG19 + kNN | 14 | 41.02% | 27.35% | 0.1594 | 20,024,384 |

The table above illustrates three points. First, the proposed model ranks first in accuracy in the augmented scenario (98.93% mean over three seeds; best run 99.20%), ahead of the already-leading original model (98.12%) and well ahead of the rest of the field: GrapeLeafNet 97.59%, PMVT-XS 96.25%, ResNet-50 95.71%, EfficientNetB0 94.37%.

Second, this accuracy is achieved with only 835,188 parameters - nearly the smallest in the table. Among the remaining 27 configurations, only ULEN (28K) and MRW-CNN (797K) are lighter, but their accuracies are only 85.52% and 73.73% respectively, tens of percentage points lower. Conversely, massive models such as VGG19 (over 20M parameters), ViT (50M), or Baseline CNN (51M) all perform considerably worse, showing that for this task, increasing model size is not proportional to accuracy.

Third, placing the proposed model on the parameter-count-vs-accuracy trade-off plane, it sits in the most desirable corner: simultaneously among the lightest and the most accurate. This is the point of real practical value, since the project's original goal was precisely a model deployable on edge devices. Figure 1 illustrates this visually: the x-axis is parameter count (log scale), the y-axis is accuracy. Each gray point is an SOTA configuration, and the red star is the proposed model - sitting distinctly in the upper-left corner, i.e., the "fewest parameters yet most accurate" region, while many models with tens of millions of parameters fall to the lower right.

![Figure 1. Parameter-count vs. accuracy trade-off across 27 SOTA configurations and the proposed model. The proposed model (red star) occupies the optimal corner: nearly the lightest, and the most accurate.](xai/tradeoff_scatter.png){width=75%}

### 7.3. Error Analysis via the Confusion Matrix

On the 373 test images in the augmented scenario, the model makes only 3 errors. The anthracnose, healthy, and leaf_curl classes are classified perfectly. The three remaining errors consist of one leaf_spot image misclassified as yellow_leaf, and two yellow_leaf images misclassified as leaf_curl.

Notably, all three errors are visually plausible rather than arbitrary confusions. Leaf spot at an advanced stage is often accompanied by a yellow halo around the lesion, so when the yellow region dominates the spotted region, the model leaning toward the yellow_leaf label is understandable. Similarly, severely yellowed leaves are often accompanied by mild wrinkling, making them look close to leaf_curl. In other words, the places where the model still errs are exactly the places where the human eye would also hesitate - a point further reinforced by the XAI interpretation below.

![Figure 2. Results of the proposed model in the augmented scenario: training curves (loss, accuracy) and the confusion matrix on the test set.](xai/tiny_results_s2.png){width=100%}

### 7.4. Component-Contribution Analysis (Ablation)

A natural question is: among the four components attached to the MobileNetV2 backbone (Triplet Attention, RES_Block, and the Tiny Transformer block - the newly proposed component), which one actually produces the accuracy? It must be stressed that **the XAI techniques in Section 8 do not answer this question** - they only reveal *which regions of the image* the model looks at, not *how much each network block contributes*. The right tool for this question is **ablation**: removing each block in turn and re-measuring accuracy. This study performs ablation at two levels.

**Level 1 - inference-time knockout (fast, upper bound).** On the *fully trained* model, each block is replaced with an identity mapping and accuracy is re-measured on the full 373 test images, without retraining. Because the model was trained *with* the removed block present, the resulting drop reflects the model's **degree of dependency** on that block (an upper bound), not its true, independent contribution.

**Table 5. Inference-time knockout (no retraining; the `full` reference = 98.93% per the ablation script's preprocessing).**

| Block removed | Accuracy | Drop vs. full |
|---|---|---|
| (none removed - full) | 98.93% | - |
| **Tiny Transformer** | **54.16%** | **−44.77 pp** |
| Triplet Attention | 96.25% | −2.68 pp |
| Both CNN attention blocks | 98.39% | −0.54 pp |
| RES_Block | 98.66% | −0.27 pp |

The results show that the *trained* model **depends very heavily on the Tiny Transformer block** - removing it collapses accuracy to 54.16% (−44.77 pp), compared with Triplet Attention (−2.68 pp) and RES_Block (−0.27 pp). This figure must be read for what it actually means: it indicates that the trained model's decision flow *passes through* the Transformer block (the downstream classification layer has "adapted" to the features the Transformer produces, so abruptly cutting it causes a collapse), **but it does not establish that this block is the cause of the accuracy** - answering that requires retraining from scratch (Level 2).

Notably, the last two rows of Table 5 show a **non-monotonic** result: removing Triplet Attention *alone* causes a larger drop (−2.68 pp) than removing *both* CNN attention blocks together (−0.54 pp) - i.e., removing more components causes less harm than removing one component. This is not a computational error - the figures are measured directly from the experiment, not a transcription slip; rather, it is a natural consequence of knockout *without retraining*: the downstream layers have adapted to one specific combination of features, so replacing a single block with identity can shift the distribution in a harmful direction, while replacing both blocks at once produces a different distribution shift that is not necessarily worse numerically. This is additional evidence, independent of the Level-2 argument, that Level-1 (knockout) figures are non-monotonic and should not be used to draw conclusions about true contribution; only Level 2 (retrain-ablation) is reliable for that purpose.

**Level 2 - retrain-ablation (standard).** To obtain a genuine contribution figure rather than an upper bound, each variant is **retrained from scratch** (with the corresponding block removed entirely from the architecture) under the exact Augmented scenario, with the same seed and the same number of epochs, then evaluated on the test set.

**Table 6. Retrain-ablation - each variant retrained from scratch (Augmented scenario).**

| Variant | Test Accuracy | Correct/373 | F1 (Macro) | Recall (Macro) | Parameters |
|---|---|---|---|---|---|
| full (all blocks) | 98.66% | 368/373 | 0.9871 | 0.9868 | 835,188 |
| w/o Tiny Transformer | 98.93% | 369/373 | 0.9897 | 0.9896 | 719,860 |
| w/o Triplet Attention | 98.39% | 367/373 | 0.9846 | 0.9845 | 834,888 |
| w/o RES_Block | 98.93% | 369/373 | 0.9897 | 0.9895 | 834,929 |
| w/o both CNN attention blocks | 98.93% | 369/373 | 0.9897 | 0.9895 | 834,629 |

![Figure 3. Retrain-ablation: test accuracy of five variants (each retrained from scratch). The bars are nearly identical - the differences fall within the noise band.](ablation_accuracy.png){width=70%}

**Remark (important).** The retrain-ablation results **differ sharply** from the Level-1 knockout, and these are the figures that reflect the true contribution. All five variants land within **367-369/373 correct images - a spread of at most 2 images** - squarely inside the **run-to-run noise band**. Evidence that this is noise rather than signal: the retrained `full` variant here reaches only 98.66%, about 0.5 pp below the 99.20% best-run figure from Section 7.1 (and close to the 3-seed mean of 98.93%) - the natural run-to-run fluctuation is *larger* than any difference between variants. Most notably, **removing the Tiny Transformer block entirely does not reduce accuracy - it is actually 1 image higher** (98.93%, 719,860 parameters): a purely convolutional version of the Tiny architecture, when retrained, compensates on its own and reaches the same accuracy level.

The conclusion drawn is therefore: **on this chili dataset - already near saturation at ~98.9% - no single component (Transformer, Triplet, RES_Block) contributes an amount of accuracy that is distinguishable from noise.** This does *not* contradict Level 1: knockout measures the *dependency* of an already-trained model (which routes its decisions through the Transformer and is therefore heavily dependent on it), while retraining measures the *marginal contribution* when the network is allowed to relearn (the remainder compensates, so the marginal contribution ≈ 0). The consequence for the study's argument, adjusted accordingly in Sections 5, 7.1, and 9, is: the improvement over the original model (≈ +0.36 pp: 98.93% vs. 98.57% when both are measured over 3 seeds, at a marginal significance level) should be attributed to the **overall redesign** (the backbone truncation point, the `reduce` layer, and the training recipe: 40 epochs + label smoothing + warmup-cosine + dual learning rates) rather than to the Transformer block specifically; the value of the Transformer block here is **keeping the model compact (<1M parameters) without degrading quality**, and its potential to contribute more clearly may only manifest on harder datasets - a direction left for future work.

*(Reliability note: the Level-2 figures are a single run per variant; since every difference is below the noise threshold, a multi-seed survey reporting mean ± std would further solidify the "difference is noise" conclusion - a tightening step left for future work.)*

## 8. Model Interpretation via XAI

High accuracy alone is not enough to trust a model, since a model can perfectly well achieve a high score by latching onto spurious features (e.g., background, lighting) instead of the true diseased region. To verify this, eight explainable-AI (XAI) techniques spanning four distinct mechanism families are applied to the model *after training is complete*, cross-checked against each other (Sections 8.1-8.7) and synthesized into cross-technique agreement plus a per-disease-class conclusion (Section 8.8), followed by an additional, independent check from an external vision LLM (Sections 8.9-8.10).

For consistency, this entire section - both the eight XAI techniques and the comparison with Gemini (Sections 8.9-8.10) - uses a single shared set of weights: the **best-run checkpoint of Scenario 1 (baseline)**, which also reaches 99.20% just like Scenario 2 (see the note under Table 3). The five representative images (one per class) used for the XAI illustrations and the bounding-box localization are likewise the same set of images.

### 8.1. Grad-CAM and Grad-CAM++

Grad-CAM answers the question of which region in the last convolutional layer's feature map increases the score of the predicted class. It computes the gradient of the class-$c$ logit with respect to each feature map $A^{k}$, spatially averages it to obtain the weight $\alpha_{k}^{c} = \frac{1}{Z}\sum_{i}{\sum_{j}\frac{\partial y^{c}}{\partial A_{ij}^{k}}}$, then linearly combines the feature maps followed by ReLU: $L^{c} = ReLU\left( \sum_{k}\alpha_{k}^{c}A^{k} \right)$. This small map is upsampled to the original image size and normalized to [0,1] to form a heatmap. Grad-CAM++ improves the weight-computation step using higher-order derivatives, assigning per-pixel weights that localize better when disease appears as multiple small, discrete foci.

On the proposed model, both techniques show the CNN branch focusing correctly on diseased tissue - the rot lesion on the fruit for anthracnose, the spot cluster for leaf_spot, the chlorotic region for yellow_leaf - and largely ignoring the background. The Grad-CAM++ heatmap is tighter and sharper, separating small discrete spots rather than merging them into one large blob.

![Figure 4. Grad-CAM energy maps across the 5 disease classes (top row: original image; bottom row: heatmap overlay).](xai/xai_gradcam.png){width=100%}

![Figure 5. Grad-CAM++ energy maps - hotspots are tighter and sharper than Grad-CAM.](xai/xai_gradcampp.png){width=100%}

### 8.2. LIME

LIME does not look inside the model. It partitions the image into homogeneous superpixels, randomly toggles superpixels on and off to generate many perturbed images, feeds them through the model to obtain predictions, and then fits a simple linear model that approximates the model's behavior *locally around the original image*. Its optimization objective is $\xi(x) = \arg\min_{g}\mathcal{L}(f,g,\pi_{x}) + \Omega(g)$, where $\pi_{x}$ favors perturbed samples close to the original image and $\Omega(g)$ penalizes complexity so the explanation stays readable. The result is the set of most important superpixels, displayed as an outline. On the chili data, the region LIME outlines coincides with the Grad-CAM hotspot; since LIME uses an entirely different mechanism (masking rather than differentiation), this agreement rules out the possibility that the heatmap is merely an artifact of one particular method.

![Figure 6. LIME - outlined superpixels the model relies on for its decision.](xai/xai_lime.png){width=100%}

### 8.3. Gradient SHAP

SHAP assigns each pixel a Shapley value - its fair contribution to the prediction, based on cooperative game theory. Since exact computation is intractable, Gradient SHAP approximates it via the expected gradient along the path from a baseline image to the original image: $\phi_{i} \approx \mathbb{E}\left\lbrack (x_{i} - x_{i}') \cdot \frac{\partial f(x' + \alpha(x - x'))}{\partial x_{i}} \right\rbrack$. This is a pixel-level technique, the most fine-grained among the five core techniques (Sections 8.1-8.4). The displayed map takes the *magnitude* of the attribution (the sum of absolute values across the three color channels). The results show that pixels with strong contribution are sparse and concentrated on the diseased region, with the background contribution near zero - meaning that even at pixel-level resolution, the model does not "count the background."

![Figure 7. Gradient SHAP - positive pixel-level contributions concentrated on the diseased region.](xai/xai_shap.png){width=100%}

### 8.4. Attention Rollout

This is the technique that interprets exactly the study's new component: the Transformer block (a single layer in this configuration). Each Transformer layer produces an attention matrix, but because of the residual connection, raw attention alone does not fully reflect the information flow. Attention Rollout corrects for this by adding the identity matrix (simulating the residual path) and then row-normalizing: ${\widetilde{A}}_{l} = \frac{1}{2}(A_{l} + I)$ and $\text{Rollout} = {\widetilde{A}}_{L}\cdots{\widetilde{A}}_{1}$. The resulting map shows the Transformer concentrating attention on the center of the leaf or fruit object and largely ignoring the background - i.e., the Transformer block *genuinely attends to the correct object rather than to random noise*, consistent with the trained model's heavy dependency on this block (knockout, Section 7.4). The scope of this evidence must be read correctly: it shows that the Transformer block *is doing meaningful work* in terms of localization, **not evidence that this block is what produces the accuracy** - the accuracy-contribution question was answered separately via retrain-ablation in Section 7.4.

![Figure 8. Attention Rollout of the Tiny Transformer block - attention concentrates on the object's center, ignoring the background.](xai/xai_attn_rollout.png){width=100%}

### 8.5. Score-CAM

Score-CAM removes gradients entirely from the weight computation: each feature map is upsampled into a mask, multiplied directly onto the original image, and passed through the model to measure the increase in confidence score - the map that increases the confidence score the most receives the highest weight. The actual results on this model show **incomplete agreement**: for `healthy` and `leaf_spot`, the energy correctly outlines the leaf/spot cluster region; but for `anthracnose`, `leaf_curl`, and `yellow_leaf`, the hottest point falls on the background/photo backdrop. This is most likely because the truncated backbone's last convolutional layer only produces a 7×7 feature grid - too coarse to form an accurate mask once upsampled to 224×224. This is a known limitation of this technique at the current configuration, reported in full rather than hidden.


### 8.6. Integrated Gradients

Addressing the gradient saturation phenomenon of Grad-CAM, Integrated Gradients integrates the gradient along the entire linear interpolation path from a baseline image (all zeros) to the original image, approximated by a 50-step Riemann sum. The result yields a "speckled" energy pattern - noisier than Gradient SHAP since it does not go through a combination/ReLU step like the CAM family - but still distributed mainly on the object (leaf/fruit) rather than drifting to the background as Score-CAM does. Localization is sharpest, matching Gradient SHAP, for the `leaf_spot` class; the other classes show correctly directed but more diffuse signal.


### 8.7. Occlusion Sensitivity

The oldest perturbation-based technique: a 32×32 occluding window (stride 16 pixels) is slid across the image, measuring the drop in the predicted class's score when each region is occluded - the region whose occlusion causes the largest score drop is deemed the most important, with no gradient required. The results agree well on 3/5 classes (`healthy`, `leaf_curl`, `leaf_spot` - hotspots correctly on the leaf/spot cluster region), and are blurred or partially shifted to the image edge for `anthracnose` and `yellow_leaf`, possibly because the occluding window is still coarse relative to the lesion size.

![Figure 9. Three extended XAI techniques across the 5 disease classes (each block: top row original, bottom row heatmap). Top to bottom - Score-CAM: matches the diseased region for `healthy`/`leaf_spot`, drifts to the background for `anthracnose`/`leaf_curl`/`yellow_leaf`; Integrated Gradients: speckled noise, sharpest for `leaf_spot`; Occlusion Sensitivity: matches well for `healthy`/`leaf_curl`/`leaf_spot`.](xai/xai_extended_grid.png){width=100%}

### 8.8. Cross-Technique Agreement and XAI Conclusions per Disease Class

Having presented all eight techniques above, this section synthesizes the level of agreement from two complementary angles: first by technique mechanism, then by disease class.

**Agreement by mechanism.** Four independent mechanism families - gradient-based (Grad-CAM, Grad-CAM++), Shapley-value-based (Gradient SHAP), perturbation-based (LIME), and attention-based (Attention Rollout) - all agree on the same disease-symptom regions. Consistency across methods that differ fundamentally in their mathematical basis is strong grounds for asserting that the 99.20% accuracy is trustworthy rather than a consequence of learning spurious features. Among the eight techniques presented, the five core techniques (Grad-CAM, Grad-CAM++, Gradient SHAP, LIME, Attention Rollout) are in strong agreement; the three extended techniques (Score-CAM, Integrated Gradients, Occlusion Sensitivity) show only partial agreement, and the points of disagreement are reported in full right at each respective section - overall, 5/8 in strong agreement and 3/8 in partial agreement.

**Agreement by disease class.** Synthesizing all eight techniques above *by disease class* (rather than by technique) reveals the region the model relies on for its decision, and the level of agreement among techniques for each class:

**Table 7. Agreement of the XAI techniques by disease class.**

| Disease class | Region the model focuses on (consensus) | Remarks |
|---|---|---|
| **anthracnose** | dark, sunken rot lesion on the fruit | Grad-CAM, Gradient SHAP (clearest), and LIME correctly outline the rot lesion; Score-CAM and Occlusion drift slightly to the background - due to the lesion sitting on a high-contrast background. |
| **healthy** | evenly distributed along the leaf veins, **no abnormal focus** | The techniques agree that no "fake disease region" exists - evidence the model does not fabricate symptoms on healthy leaves. |
| **leaf_curl** | wrinkled/mosaic surface spread across the whole leaf blade | Grad-CAM broadly covers the correct wrinkled region, LIME hugs it closely, Occlusion matches the mosaic region - consistent with a whole-leaf-spread feature. |
| **leaf_spot** | discrete brown-black spot cluster | **Strongest agreement**: nearly every technique (Grad-CAM, SHAP, Integrated Gradients, Occlusion, even Score-CAM) correctly outlines the spot cluster - the most clearly localized class. |
| **yellow_leaf** | diffuse chlorosis region | Grad-CAM correctly targets the chlorotic region, but Score-CAM drifts to the background and Occlusion blurs toward the edge - the diffuse yellow boundary is harder to outline sharply than a leaf with localized spots. |

Overall, the two classes with **localized** symptoms (`leaf_spot`, `anthracnose`) are the most consistently and sharply localized by the XAI techniques; the three classes with **whole-leaf-spread** symptoms (`leaf_curl`, `yellow_leaf`) and the `healthy` class show broader heatmaps that nonetheless remain correctly on the leaf blade, not drifting to the background. This directly explains the rare `leaf_curl`/`yellow_leaf` confusion pair (Section 7.3): both are diffuse symptoms with overlapping feature regions, so the boundary between them is inherently hard to pin down - exactly as analyzed in the error-analysis section.

### 8.9. Quantitative Comparison with a Vision LLM (Gemini)

> **Framing note (read before Sections 8.9 and 8.10).** This is **not** a comparison between scientific peers. Gemini is a **general-purpose, zero-shot** multimodal LLM - never trained on the chili dataset at all - whereas the proposed model is a **specialized classifier fine-tuned** on exactly this dataset. The comparison below is therefore framed as a **deployment-context comparison** (a specialized lightweight model running locally vs. a general-purpose cloud LLM), aimed at answering the practical question *"is it worth using an off-the-shelf LLM instead of training a dedicated model for this task?"*, rather than concluding which system is "better" in an absolute sense. The areas where the LLM genuinely excels (zero-shot generalization, multitasking, natural-language explanation) are stated explicitly at the end of Section 8.10 and in the Discussion (Section 9).

Model-interpretation approaches can be split into **two mechanistically distinct groups**:

**Table 8. Comparison of the two interpretation mechanism groups: internal XAI vs. the vision LLM.**

| Criterion | Group 1 - Internal XAI (Sections 8.1-8.7) | Group 2 - Vision LLM (Gemini) |
|---|---|---|
| Method | reads gradients/attention/perturbation *inside* the trained model, outlining high-feature regions | *looks directly at the raw image* and performs general visual reasoning, with no knowledge of the model |
| Input | preprocessed image + internal model access | raw image only |
| Output | heatmap / mask - requires further human interpretation | bounding box + natural-language label/description |
| Model dependence | yes - tied to the exact trained weights | no - fully independent |
| Role | confirms the model looks at the correct diseased region | an independent "second opinion" for cross-checking |

The eight techniques in Sections 8.1-8.7 all belong to Group 1. Group 2 is tested here: the raw image is given directly to a real multimodal LLM, with no preprocessing or internal model access, to localize the abnormal region and self-diagnose the disease. This step is performed by calling the **Gemini 3.1 Flash Lite** API directly (model `gemini-3.1-flash-lite` via Google AI Studio), so it can be re-run at any time; the model returns bounding-box coordinates directly (normalized to 0-1000) for the diseased region. On 5 representative images (1 per class, the same as the XAI sections 8.1-8.7), Gemini is asked to (1) draw a rectangular box around the clearest symptom region and (2) self-classify the image into exactly one of the 5 defined disease labels (no other label allowed), within the same API call. To quantitatively compare the two groups, Gemini's box (Group 2) is compared against boxes derived from two internal sources of the model (Group 1) - **Grad-CAM** (CNN branch) and **Attention Rollout** (Transformer branch, the newly proposed component) - by binarizing the heatmap at an energy threshold of 0.5 and taking the bounding box of the remaining region. Two metrics are used: standard **IoU** (Intersection over Union), and **Containment** - the fraction of Gemini's box area that lies within the internal box - more appropriate here since the internal box (from the thresholded heatmap) is typically much larger than Gemini's box, which hugs the disease region tightly.

**Table 9. IoU/Containment between Gemini's box and the internal boxes on the 5 representative images.**

| Class | IoU Grad-CAM | Containment Grad-CAM | IoU Attention Rollout | Containment Attention Rollout |
|---|---|---|---|---|
| anthracnose | 0.37 | 0.57 | 0.58 | 0.58 |
| healthy | 0.75 | 0.75 | 0.27 | 0.27 |
| leaf_curl | 0.35 | 0.40 | 0.22 | 0.22 |
| leaf_spot | 0.04 | 1.00 | 0.03 | 0.56 |
| yellow_leaf | 0.34 | 0.36 | 0.31 | 0.33 |
| **Mean (5/5 images)** | **0.369** | **0.616** | **0.281** | **0.390** |

![Figure 10. Visual comparison of Grad-CAM/Attention Rollout (internal) boxes against Gemini (LLM) boxes on 5 representative images, with IoU/Containment, Gemini's self-diagnosed label, and per-image latency.](xai/gemini_iou/iou_comparison_grid__gemini-3.1-flash-lite.png){width=100%}

**Remark:** Grad-CAM achieves higher mean IoU/containment than Attention Rollout when compared against Gemini's box (0.369/0.616 vs. 0.281/0.390). This does not contradict Attention Rollout's role described in Section 8.4: it confirms that the Transformer locks onto the object (leaf/fruit) in general - a coarser-grained claim (object vs. background) - whereas Grad-CAM operates on local feature maps and therefore localizes more tightly to the specific lesion region, closer to the kind of region an LLM's bounding box typically outlines. The two techniques thus provide two complementary, not competing, types of evidence.

**Extension to the full 373-image test set.** So that the measurement does not rest on only 5 representative images, the same pipeline (heatmap binarization at threshold 0.5 into a bounding box, then compared against Gemini's box) was run on the **full 373 test images**. At full scale, the mean IoU is noticeably lower than on the 5 illustrative images - entirely expected, since the 5 representative images are "clean" cases (a single, clear leaf/fruit, simple background), whereas the full set includes many images with overlapping leaves or complex backgrounds, causing the (typically large) heatmap box and the (very tight) Gemini box to diverge more.

**Table 10. Mean IoU/Containment over the full 373 images (Gemini's box vs. internal boxes).**

| Internal source | IoU (373 images) | Containment (373 images) |
|---|---|---|
| Grad-CAM (CNN branch) | 0.285 | 0.521 |
| Attention Rollout (Transformer branch) | 0.242 | 0.372 |

Although the absolute values drop compared to the 5-image sample, **the ordering between the two internal sources is preserved** (Grad-CAM > Attention Rollout on both IoU and containment), matching the conclusion drawn from the 5 images. In other words, the absolute IoU between the heatmap-box and the bbox is sensitive to the binarization threshold and image complexity, but the *comparative relationship* between the two techniques is stable across the full set. Grad-CAM's containment (0.521) remains markedly higher than its IoU, confirming that Gemini's box largely sits inside the broader heatmap region - i.e., the two sources *agree on location* even without tightly matching box size.

![Figure 11. Mean IoU/Containment per class over the full 373 images (Grad-CAM and Attention Rollout vs. Gemini's box).](xai/gemini_iou/full_test_iou_by_class__gemini-3.1-flash-lite.png){width=100%}

**Gemini's self-diagnosis capability (beyond region localization):** on the 5 representative images, Gemini self-classifies correctly on 4/5 (80%) - its only error is on `leaf_curl`, misdiagnosed as `yellow_leaf`. Notably, this is exactly the class pair on which both the proposed model (Section 7.3, the `leaf_curl`/`yellow_leaf` error) and Gemini itself on the full set (Section 8.10, 373 images, 54/82 `leaf_curl` images misclassified in this exact direction) both make errors - indicating that this is an objectively hard-to-distinguish symptom pair visually, not a weakness specific to any one system.

**Cross-checking between 2 Gemini versions (stability check for the conclusions):** the same pipeline was also run with `gemini-2.5-flash` (an earlier version, free-tier quota of only 20 calls/day, ~6× slower: 8,332 ms/image) and gave consistent conclusions: the same 4/5 (80%) self-diagnosis accuracy, the same single error of `leaf_curl` misclassified as `yellow_leaf`, and the same Grad-CAM > Attention Rollout ranking on IoU/containment (0.384/0.650 vs. 0.273/0.375). Consistency between two independent Gemini versions further reinforces the reliability of the conclusions above, indicating they are not an artifact specific to one particular model version. The report uses `gemini-3.1-flash-lite` as the primary figure because of its higher quota (500 calls/day) and considerably faster response.

**Scope & extensions:** the bounding-box localization has been both visually illustrated on 5 representative images (one per class, Figure 10) *and* quantitatively measured on the full 373 test images (Table 10), and the classification aspect has likewise been evaluated on the full 373 images (Section 8.10) - so the quantitative figures are no longer limited to a small sample. The remaining limitation is chiefly that the heatmap binarization threshold is currently fixed at 0.5; surveying additional thresholds would reveal the sensitivity of IoU and could raise the absolute values. This study also attempted to diversify the comparison source with two other free multimodal LLMs (Gemma 4, Nemotron VL via OpenRouter), but the free-tier infrastructure was not stable enough to obtain consistent figures, so the report uses Gemini as the representative; adding further LLMs (Llama-4, GPT) is a natural extension when resources allow.

### 8.10. Comparison with a Large LLM (Gemini 3.1 Flash Lite)

To test whether the lightweight model loses to a large LLM on classification accuracy, and at what latency cost, an independent script runs both systems on the **full 373-image test set**: the proposed model infers locally on CPU, while **Gemini 3.1 Flash Lite** is called via the real API per image (5-second gaps to respect the 15-calls/minute free-tier limit), independently across images. Three axes are measured per call: **accuracy**, **latency**, and **interpretability** (Gemini is asked for a visually grounded explanation per prediction).

**Results (full 373-image test set):**

**Table 11. Comparison of the proposed model with Gemini on the full 373-image test set.**

| System | Accuracy (373 images) | Latency/image | Decision explanation |
|---|---|---|---|
| **RTR-LiteFormer-Tiny (local CPU)** | **370/373 (99.20%)** | **22.9 ms** | none (only a 5-class probability vector) |
| Gemini 3.1 Flash Lite | 293/373 (78.55%) | 2,496 ms | yes (a natural-language description of the visual symptoms) |

> This 99.20% figure matches the Section 7.1 best-run checkpoint exactly, since both use the same full 373-image test set rather than a sub-sample.

![Figure 12. Comparison of the proposed model with Gemini 3.1 Flash Lite on the full 373-image test set: per-class and overall accuracy (left), direct accuracy comparison between the two systems (right).](xai/gemini_iou/full_test_classification__gemini-3.1-flash-lite.png){width=100%}

**Accuracy.** The proposed model misses only 3/373 images (99.20%), while Gemini misses 80/373 (78.55%), with errors **concentrated in a systematic bias toward `yellow_leaf`** (71/80 errors) rather than spread evenly. It hits `leaf_curl` hardest - **54/82 images (66%) misclassified as `yellow_leaf`** - while the remaining errors are scattered thinly across the other classes; Gemini gets `yellow_leaf` (73/75) and `leaf_spot` (72/76) almost entirely right, but its bias toward `yellow_leaf` drags down everything else. The same **`leaf_curl`/`yellow_leaf` boundary** that trips up the proposed model (Section 7.3) and the bounding-box measurement (Section 8.9) trips up Gemini even harder - confirming this is an objectively hard boundary on this dataset, one **the proposed model has largely overcome (3 errors total) while Gemini has not (54 errors on this class alone)**.

**Interpretability.** This is the one thing Gemini has that the proposed model lacks: a natural-language explanation per prediction, correctly grounded for classes like `anthracnose` and `leaf_spot`. Its one representative *error* is telling: for a `leaf_curl` image misread as `yellow_leaf`, it explains - *"The leaf shows patchy yellowing (chlorosis), not the curling or dark-spot pattern characteristic of other diseases."* - showing it genuinely "saw" the yellow tint and reasonably, if wrongly, prioritized it. The proposed model, by contrast, only outputs a probability vector; its "why" must be inferred indirectly via the eight XAI techniques above. The two systems trade off: fast and correct but **"mute"** vs. slower and more error-prone but able to **explain itself in words**.

**Latency.** Across 373 real calls, Gemini takes a median of **2,117 ms/image** (mean 2,496 ms) vs. **~22.9 ms/image** for the proposed model running locally on CPU (≈44 images/second, ample for real-time diagnosis even without a discrete GPU) - **roughly 92× faster** by median (~109× by mean). This counts only the API round-trip itself, excluding the mandatory 5-second inter-call gap and failed-call retries, so it is a fair comparison of pure response time; network latency is nonetheless an inherent cost of any cloud-LLM deployment. Beyond speed, the proposed model has practical deployment advantages Gemini lacks: it is small enough (835,188 parameters, ~3.3 MB) to run fully offline on a phone, has near-zero marginal cost after training, keeps image data local, and outputs a structured, hard-limited 5-class vector convenient for automated pipelines.

For fairness, Gemini's own genuine advantages should be noted: it reaches 78.55% **with no training at all** on this dataset (fairly strong zero-shot generalization), its free-form output can describe diseases **outside the 5 defined labels** (the proposed model cannot), and it is inherently multi-task, unlike the proposed model's single-task classifier that would need retraining for any other use. In short, the proposed model wins decisively within its trained scope (speed, cost, accuracy on 5 fixed classes), while the LLM offers flexibility for novel or open-ended situations. Raw per-image data and reproducible scripts are listed in the *Data Appendix* at the end of this report.

## 9. Discussion and Future Work

The project's "both light and accurate" goal is met (mean 98.93% over three seeds, standard deviation 0.27; under one million parameters, ranking first in the SOTA comparison), but the ablation analysis in Section 7.4 demands a **cautious statement about the *cause***: the hypothesis that the Transformer block raises accuracy by supplying global features **is not confirmed by retrain-ablation** on this chili dataset - one already near saturation (~98.9%) and thus not "hard" enough for any single component to make a difference distinguishable from noise. The +0.36 pp improvement over the original model is therefore attributed to the **overall redesign**, with the potential of global features left to be verified on harder datasets. The very small gap between the non-augmented and augmented scenarios (98.57% vs. 98.93%, within the noise band) reinforces this "easy data" reading: the architecture is already strong enough to learn well without augmentation, whose main remaining value is as an insurance layer against overfitting. Separately, compressing the Transformer's embedding dimension to 64 was tried to make the model even lighter, but accuracy dropped noticeably, so 128 dimensions was kept.

The study still has several limitations, each with a corresponding remedy:

- **Generalization:** the model has been evaluated on only one chili dataset, so it should be cross-tested on multiple other crop datasets (as the original paper did across seven).
- **Deployment "lightness":** latency was measured only on Kaggle infrastructure, not on real edge hardware (Raspberry Pi, a phone) nor for RAM consumption, so these should be measured directly on edge hardware after quantization/pruning.
- **Ablation rigor:** the Level-2 figures (Section 7.4) are a single run per variant, so they should be re-run across multiple seeds to report mean ± std (confirming the differences are noise), while extending the sweep to Transformer depth/number of attention heads (trying depth = 2 on harder data).
- **XAI interpretation:** the eight techniques are illustrated on 5 representative images; the bounding-box and Gemini classification were measured on all 373 images, but IoU still depends on a fixed 0.5 binarization threshold, and Score-CAM drifts to the background for 3/5 classes because of the coarse 7×7 feature grid (Section 8.5), so future work should survey multiple thresholds, improve feature-map resolution, and try other LLMs (GPT, Llama) when resources permit.

## 10. Conclusion

This study reproduced the RTR_Lite_MobileNet model and, building on it, proposed the **RTR-LiteFormer-Tiny** variant - a hybrid architecture combining a lightweight CNN with a small Transformer block that borrows three techniques from modern LLMs. The main results and contributions are:

- **Architecture:** a truncated MobileNetV2 backbone coupled with a small Transformer block that borrows three techniques from modern LLMs (2D-RoPE, GQA, RMSNorm) - following the Vision Transformer paradigm, not an actual language model. The Transformer block's role is to **keep the model under one million parameters without degrading quality**, rather than being the primary source of accuracy (Section 7.4).
- **Accuracy:** averaged over **3 seeds**, **98.93%** (standard deviation 0.27; macro-F1 0.9896) in the augmented scenario (best single run 99.20%), with only **835,188 parameters** - **on par with the original model** (98.57%, standard deviation 0.15) but consistently slightly higher (+0.36 pp) while using **~19% fewer parameters**, and ranking first among 27 configurations from 15 SOTA studies.
- **Ablation:** a component-contribution analysis (knockout and retrain-ablation) shows that, on a chili dataset already near saturation (~98.9%), the differences among variants fall within the noise band - the improvement over the original model stems from the overall redesign rather than the Transformer block alone, while the potential of global features remains to be verified on harder datasets.
- **Interpretability:** eight XAI techniques (5/8 in strong agreement) confirm that the model bases its decisions on the correct disease-symptom regions.
- **Comparison with a large LLM:** a quantitative, reproducible comparison against Gemini (real API calls) on the **full 373-image test set** shows the proposed model reaching 99.20% accuracy (versus 78.55% for Gemini) and running roughly 92× faster, reinforcing its feasibility for edge deployment.

Overall, combining a lightweight CNN with a small Transformer is a feasible and effective direction for plant disease diagnosis on resource-constrained devices.

## References

### A. 15 SOTA papers used in the comparison (corresponding to the "Paper" column of Table 4)

[01] R. Maurya, S. Mahapatra, L. Rajput, *A Lightweight Meta-Ensemble Approach for Plant Disease Detection Suitable for IoT-Based Environments*, IEEE Access, 2024. DOI: 10.1109/ACCESS.2024.3367443.

[02] Md M. Rahman et al., *MaizeFormerX: a lightweight vision transformer with cross-scale attention for explainable maize leaf disease diagnosis*, Scientific Reports, 2026.

[03] P. Gole, P. Bedi, S. Marwaha, Md. A. Haque, C.K. Deb, *TrIncNet: a lightweight vision transformer network for identification of plant diseases*, Frontiers in Plant Science, vol. 14, 1221557, 2023.

[04] D.S. Joseph, P.M. Pawar, K. Chakradeo, *Real-Time Plant Disease Dataset Development and Detection of Plant Disease Using Deep Learning*, IEEE Access, 2024. DOI: 10.1109/ACCESS.2024.3358333.

[05] S. Duhan, P. Gulia, N.S. Gill, E. Narwal, *RTR_Lite_MobileNetV2: A lightweight and efficient model for plant disease detection and classification*, Current Plant Biology, vol. 42, 100459, 2025. (also the original paper of this study - item [1] in list B below).

[06] G. Li, Y. Wang, Q. Zhao, P. Yuan, B. Chang, *PMVT: a lightweight vision transformer for plant disease identification on mobile devices*, Frontiers in Plant Science, vol. 14, 1256773, 2023. DOI: 10.3389/fpls.2023.1256773.

[07] S. Bhagat, M. Kokare, V. Haswani, P. Hambarde, T. Taori, P.H. Ghante, D.K. Patil, *Advancing real-time plant disease detection: A lightweight deep learning approach and novel dataset for pigeon pea crop*, Smart Agricultural Technology, vol. 7, 100408, 2024.

[08] Y. Gong et al., *An ultralightweight efficient network for image-based plant disease and pest infection detection*, Precision Agriculture, 2023. DOI: 10.1007/s11119-023-10020-0.

[09] B. Yang, M. Li, F. Li, Y. Wang, Q. Liang, R. Zhao, C. Li, J. Wang, *A novel plant type, leaf disease and severity identification framework using CNN and transformer with multi-label method*, Scientific Reports, 2024. DOI: 10.1038/s41598-024-62452-x.

[10] S. Hemalatha, J.J.B. Jayachandran, *A Multitask Learning-Based Vision Transformer for Plant Disease Localization and Classification*, International Journal of Computational Intelligence Systems, vol. 17, 188, 2024. DOI: 10.1007/s44196-024-00597-3.

[11] Mishra et al., *Deep learning-based disease detection in potato and mango leaves: a comparative study of CNN, AlexNet, ResNet, and EfficientNet*, Scientific Reports, 2025.

[12] J. Rahaman, P. Paul, A. Chowdhury, M. Quamruzzaman, *A customized MobileNetV3Large-based deep learning framework for plant disease detection*, Discover Artificial Intelligence, vol. 6, 110, 2026. DOI: 10.1007/s44163-025-00733-8.

[13] Karthik et al., *GrapeLeafNet: A Dual-Track Feature Fusion Network With Inception-ResNet and Shuffle-Transformer for Accurate Grape Leaf Disease Identification*, IEEE Access, 2024. DOI: 10.1109/ACCESS.2024.3361044.

[14] R. Sujatha, S. Krishnan, J.M. Chatterjee, A.H. Gandomi, *Advancing plant leaf disease detection integrating machine learning and deep learning*, Scientific Reports, vol. 15, 11552, 2025.

[15] M. Ali, S. Mouatassim, M. El Haji, J. Benhra, *Plant disease detection using vision transformers*, International Journal of Electrical and Computer Engineering (IJECE), vol. 15, no. 2, pp. 2334-2344, 2025. DOI: 10.11591/ijece.v15i2.pp2334-2344.

### B. Base methods, architectures, and XAI techniques

[1] M. Sandler, A. Howard, M. Zhu, A. Zhmoginov, L.-C. Chen, "MobileNetV2: Inverted Residuals and Linear Bottlenecks," *CVPR*, 2018.

[2] J. Hu, L. Shen, G. Sun, "Squeeze-and-Excitation Networks," *CVPR*, 2018.

[3] Q. Wang et al., "ECA-Net: Efficient Channel Attention for Deep Convolutional Neural Networks," *CVPR*, 2020.

[4] D. Misra, T. Nalamada, A.U. Arasanipalai, Q. Hou, "Rotate to Attend: Convolutional Triplet Attention Module," *WACV*, 2021.

[5] A. Vaswani et al., "Attention Is All You Need," *NeurIPS*, 2017.

[6] J. Su et al., "RoFormer: Enhanced Transformer with Rotary Position Embedding," *Neurocomputing*, 2024.

[7] J. Ainslie et al., "GQA: Training Generalized Multi-Query Transformer Models from Multi-Head Checkpoints," *EMNLP*, 2023.

[8] B. Zhang, R. Sennrich, "Root Mean Square Layer Normalization," *NeurIPS*, 2019.

[9] R.R. Selvaraju et al., "Grad-CAM: Visual Explanations from Deep Networks via Gradient-based Localization," *ICCV*, 2017.

[10] A. Chattopadhyay et al., "Grad-CAM++: Improved Visual Explanations for Deep Convolutional Networks," *WACV*, 2018.

[11] M.T. Ribeiro, S. Singh, C. Guestrin, "Why Should I Trust You? Explaining the Predictions of Any Classifier," *KDD*, 2016.

[12] S.M. Lundberg, S.-I. Lee, "A Unified Approach to Interpreting Model Predictions," *NeurIPS*, 2017.

[13] S. Abnar, W. Zuidema, "Quantifying Attention Flow in Transformers," *ACL*, 2020.

------------------------------------------------------------------------

**Data & Code Availability.** The chili pepper disease dataset, the training code for both models (PyTorch notebooks), the ablation analysis code, and all scripts for the vision-LLM comparison (bounding-box localization and classification on 373 images) are available upon reasonable request for the purpose of reproducing these results.
