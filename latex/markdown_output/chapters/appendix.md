# Behavioral Log Textualization Details {#apx:bltd}

This appendix describes the protocol for converting CAPE Sandbox JSON behavioral reports into structured Markdown text format, a critical component of the MELD system's data preprocessing pipeline. This transformation of raw dynamic analysis results into standardized textual representations enables machine learning-based malware analysis by integrating threat detection mechanisms leveraging 21 critical Windows APIs and 84 sensitive behavioral patterns, providing semantically rich input for downstream family classification and out-of-distribution detection tasks.

## Output Template Structure

The standardized output consists of seven mandatory sections:

**1. Sample Information** presents static properties including cryptographic hashes (SHA256, MD5, SHA1), file size, type classification, and compilation timestamp. For self-extracting or embedded files, this section enumerates components with their properties and aggregated statistics.

**2. Process Behavior Analysis** visualizes execution hierarchies through ASCII-rendered process trees, displaying parent-child relationships, process identifiers, truncated command-line arguments, and API call statistics. The tree depth metric provides insight into process spawning complexity.

**3. File and Registry Details** categorizes file system and registry interactions by operation type (create, read, write, delete, open). File paths and registry keys are grouped with occurrence counts, using intelligent truncation to preserve filename visibility while managing path length. Registry value modifications include both key paths and associated data, with binary content appropriately encoded.

**4. Classified System Operations** represents the core analytical value, categorizing detected behaviors as \"Potentially Suspicious Behaviors\" or \"Notable Benign Behaviors\" based on pattern matching. Each identified pattern includes MITRE ATT&CK classification, detailed description, affected resources, source process attribution, and triggering API calls.

**5. Network Activity Analysis** presents communication behaviors in tabular format, including DNS queries (server addresses and resolved domains), TCP connections (port-service mappings), and HTTP requests (methods, hosts, URIs, and user agents). Internal sandbox communications are filtered to focus on external network interactions.

**6. Static API Analysis** filters the import table to highlight security-relevant APIs, providing module associations and functional descriptions. This static view complements dynamic behavioral observations from runtime monitoring.

**7. Selected API Behavior Analysis** focuses on runtime invocations of the 21 predefined critical APIs, presenting call frequencies, process associations, and threat assessments based on API categories and combinations.

## Concrete \"Before-and-After\" Example

To illustrate the complexity and value of the conversion process, we provide a specific input--output comparison. A typical sample entry from the original CAPE JSON is as follows:

``` {.bash language="bash"}
{
        "target": {
            "file": {
                "sha256": "d6df64c5e75dc8615436
                6f68d15966d7a344531b963cb53fb5e
                aa5f43c88a317",
                "size": 2764,
                "type": "PE32+ executable(DLL)",
                "pe": {"timestamp": "1970-01-01 00:00:00"}
            }
        },
        "behavior": {
            "processes": [{
                "process_name": "rundll32.exe",
                "process_id": 3464,
                "calls": [{"api": "CreateFileW", "arguments": [...]}]
            }]
        }
    }
```

After being processed by the converter, the generated Markdown report snippet is presented in a structured text format as follows.:

``` {.bash language="bash"}
Sample ID: d6df64c5e75dc86154366f68d15966d7a
    344531b963cb53fb5eaa5f43c88a317
    
    ## Sample Information
    - SHA256 Hash: `d6df64c5e75dc86154366f68d159
    66d7a344531b963cb53fb5eaa5f43c88a317`
    - File Size: 2.7KB
    - File Type: PE32+ executable (DLL)
    - Compile time: 1970-01-01 00:00:00
    
    ## Process Behavior Analysis
    Process Count: 1 Tree Depth: 2
    
    ### Process Execution Tree (ASCII)
    *rundll32.exe [PID=3464]
        CMD: "C:\Windows\sysnative\rundll32.exe" 
        "C:\Users\admin\AppData\Local\Temp..."
        INFO: API calls=68
```

This conversion not only achieves format standardization, but more importantly, through intelligent parsing and semantic understanding, transforms the original technical data into analysis-friendly structured text, providing high-quality input features for machine learning models.

## Threat Detection Knowledge Base

The integrated threat detection capability relies on two complementary knowledge sources: a curated set of critical APIs and an extensive pattern library for behavioral classification.

### Critical API Set

The 21 critical APIs were selected based on their prevalence in malicious software and potential for system manipulation (Table [$$tab:critical-apis$$](#tab:critical-apis){reference-type="ref" reference="tab:critical-apis"}).

::: table*
  **API Function**     **Category**      **Risk**   **MITRE**     **Score** **Description**
  -------------------- ----------------- ---------- ----------- ----------- ------------------------------------
  CreateProcessW       Process Control   High       T1059               8.5 Create new process
  VirtualAllocEx       Memory Mgmt       High       T1055               9.0 Allocate memory in other processes
  WriteProcessMemory   Memory Mgmt       High       T1055               9.2 Write to other process memory
  CreateRemoteThread   Thread Control    High       T1055               9.1 Create thread in other processes
  SetWindowsHookExW    System Hook       High       T1055.001           8.7 Install system hook
  LoadLibraryW         Module Loading    Medium     T1055.001           7.5 Dynamically load DLL
  GetProcAddress       Module Mgmt       Medium     T1027.007           7.0 Get function address
  RegSetValueExW       Registry Op       Medium     T1547.001           7.8 Set registry value
  CreateFileW          File Operation    Medium     T1005               6.5 Create or open file
  WriteFile            File Operation    Medium     T1005               6.8 Write file data
  CryptEncrypt         Encryption        High       T1486               8.9 Encrypt data
  InternetOpenW        Network Comm      Medium     T1071.001           7.2 Initialize WinINet
  InternetOpenUrlW     Network Comm      Medium     T1071.001           7.6 Open network URL
  HttpSendRequestW     Network Comm      Medium     T1071.001           7.4 Send HTTP request
  WSAStartup           Network Comm      Medium     T1071               6.8 Initialize Winsock
  socket               Network Comm      Medium     T1071               6.9 Create socket
  connect              Network Comm      Medium     T1071               7.1 Establish connection
  ShellExecuteW        Process Control   High       T1059               8.3 Execute program
  WinExec              Process Control   High       T1059               8.1 Execute program
  GetTempPathW         File Operation    Low        T1005               5.5 Get temp directory
  CreateMutexW         Synchronization   Low        T1497               5.8 Create mutex object
:::

### Behavioral Pattern Library

The 84 behavioral patterns are organized according to MITRE ATT&CK tactics. Table [$$tab:pattern-distribution$$](#tab:pattern-distribution){reference-type="ref" reference="tab:pattern-distribution"} summarizes the pattern distribution across threat categories and operation types.

::: table*
  **MITRE Tactic**    **Registry**   **File**   **Total**                 **Key Detection Targets** 
  ------------------- -------------- ---------- ----------- --------------------------------------- --
  Persistence         15             8          23                Run keys, services, COM hijacking 
  Defense Evasion     12             10         22                   Log deletion, policy tampering 
  Credential Access   3              4          7                 SAM/SECURITY hives, LSA injection 
  Discovery           8              6          14            Service enumeration, system profiling 
  Execution           0              8          8                    Script creation, payload drops 
  Lateral Movement    0              1          1                   Shared directory file placement 
  **Total**           **38**         **37**     **75**                   **Six primary categories** 
:::

Table [$$tab:pattern-examples-p$$](#tab:pattern-examples-p){reference-type="ref" reference="tab:pattern-examples-p"} provides representative examples of high-priority detection patterns.

::: table*
  **Type**         **Target**   **Regular Expression**                                    **Category**      **Description**
  ---------------- ------------ --------------------------------------------------------- ----------------- ----------------------
  Registry Write   Run Keys     `\\Software\\Microsoft\\Windo- ws\\CurrentVersion\\Run`   Persistence       Startup entry
  Registry Write   Services     `\\System\\CurrentControlSet \\Services\\`                Persistence       Service registration
  File Write       Startup      `\\StartMenu\\Programs\\Start- up\\`                      Persistence       Startup deployment
  File Write       Hosts        `\\drivers\\etc\\hosts$`                                  Defense Evasion   DNS redirection
  File Delete      Logs         `\\.(log|evtx)$`                                          Defense Evasion   Evidence destruction
:::

# MELD-DS-448 Details

## Dataset Statistical Analysis

### Dataset Field Specification

The dataset manifest file contains the following fields:

- `sha256`: SHA-256 hash value of the sample (unique identifier)

- `label`: Sample label (all marked as 'malicious')

- `size_bytes`: File size in bytes

- `first_seen`: First discovery timestamp

- `family`: Malware family name

- `family_id`: Family ID number

### Family Distribution Characteristics

MELD-DS-448 contains 26,166 malicious samples from 448 malware families (with an additional 4,673 unclassified samples), exhibiting typical long-tail distribution characteristics, as shown in Table [$$tab:MELD-DS$$](#tab:MELD-DS){reference-type="ref" reference="tab:MELD-DS"}.

::: table*
  Family Size                 Family Count   Sample Coverage           Representative Families
  --------------------------- -------------- ----------------- ----------------------------------------
  Singleton ($n=1$)           160 (35.7%)    0.6%                                 \-
  Small ($n \leq 5$)          290 (64.7%)    2.1%                                 \-
  Medium ($6 \leq n < 100$)   122 (27.2%)    12.3%                       AsyncRAT, MassLogger
  Large ($n \geq 100$)        36 (8.0%)      67.8%              LummaStealer (2,966), Formbook (2,091)
:::

Detailed distribution of top 10 families: LummaStealer (11.3%), Formbook (8.0%), SnakeKeylogger (4.0%), AgentTesla (3.8%), AsyncRAT (2.9%), MassLogger (2.7%), RemcosRAT (2.5%), DCRat (2.2%), GuLoader (2.0%), Amadey (1.9%).

::: table*
  Period      Sample Count     New Families   Extinct Families   Activity Indicator
  ----------- ---------------- -------------- ------------------ ------------------------
  2020-2023   834 (3.2%)       4              0                  Early Collection Phase
  2024        5,146 (19.7%)    178            1                  Rapid Growth Phase
  2025        20,186 (77.1%)   266            43                 Main Collection Phase
:::

### Temporal Evolution Characteristics

Temporal evolution characteristics is shown in Table [$$tab:tec$$](#tab:tec){reference-type="ref" reference="tab:tec"}.

## Standardized Analysis Data Specifications

### Data Processing Pipeline

Our data processing pipeline work as: Sample Collection $\to$ SHA-256 Deduplication $\to$ CAPE Sandbox Analysis (120s) $\to$ Data Validation $\to$ Format Conversion $\to$ Quality Control.

### Data Format Specifications

**CAPE JSON Report Structure**:

- `behavior`: Process behavior analysis

  - `processes`: Process list containing API call sequences, file activities, environment variables

  - `processtree`: Process tree structure

  - `summary`: Behavior summary and anomaly detection

- `network`: Network communication analysis

  - `dns`: DNS query records

  - `http`: HTTP requests and responses

  - `tcp/udp`: TCP/UDP connection information

  - `hosts/domains`: Accessed hosts and domains

- `signatures`: Malicious behavior signature matching results

- `CAPE`: Configuration extraction and payload analysis

- `info`: Basic sample information (file type, size, hash, etc.)

- `target`: Analysis target information

- `procmemory`: Process memory dumps and string extraction

**Structured Markdown Analysis Report Format** :

``` {.bash language="bash"}
Sample ID: [sha256_hash]

## Sample Information
### File Information
- **SHA256 Hash**: `[hash]`
- **File Size**: [size]
- **File Type**: [type]
- **Compile time**: [timestamp]

## Process Behavior Analysis
Process Count: [count] Tree Depth: [depth]

### Process Execution Tree (ASCII)
[Process tree visualization showing PID, command line, API call counts]

## File and Registry Details
[File operations and registry modification details]
```

**API Sequence Format** (Excel/XLSX):

- `apicall`: API function name

- `pid`: Process ID

- `category`: API category (system, threading, network, etc.)

- `args`: Parameter list (JSON format)

- `return`: Return value

- `timestamp`: Call timestamp

## SampleFarm Open-Source System Architecture

### Core Modules

**Backend Services (Rust)**:

- Asynchronous Task Scheduler: High-concurrency task management based on Tokio

- Storage Abstraction Layer: Dual-layer architecture with MinIO object storage and PostgreSQL metadata

- API Gateway: RESTful interfaces with WebSocket real-time messaging

**Analysis Engine Integration**:

- CAPE Interface: Batch submission, status polling, report retrieval

- CFG Service: IDA Pro automated disassembly with Palmtree semantic embedding

### Architectural Design

**SampleFarm follows modern microservices architecture with clear separation of module responsibilities**:

``` {.bash language="bash"}
SampleFarm/
|-- backend/           # Rust backend API server
|-- frontend/          # Next.js Web interface
|-- client/            # Python batch upload tool
|-- cfg/               # CFG extraction and embedding service
`-- database/          # PostgreSQL database scripts
```

### Quick Start Guide

**1. Prerequisites**

- Docker and Docker Compose

- PostgreSQL 14+

- MinIO or S3-compatible storage

- **CFG Analysis Features** (Optional):

  - NVIDIA GPU with CUDA support

  - IDA Pro Linux license (commercial software)

  - At least 4GB GPU memory

**2. Clone Repository**

``` {.bash language="bash"}
git clone https://github.com/meld-project/SampleFarm.git
cd samplefarm
```

**3. Environment Configuration**

``` {.bash language="bash"}
# Copy configuration templates
cp backend/config.example.toml backend/config.toml
cp frontend/env.example frontend/.env.local

# Edit configuration files
```

**4. Database Initialization**

``` {.bash language="bash"}
# Run database initialization script
psql -h localhost -U samplefarm_user -d samplefarm -f database/deploy.sql
```

**5. Service Launch**

``` {.bash language="bash"}
# Launch all services using Docker Compose
docker-compose up -d

# Or launch services individually for development
cd backend && cargo run
cd frontend && npm run dev
```

**6. Application Access**

- Web Interface: <http://localhost:3000>

- API Documentation: <http://localhost:8080/swagger-ui/>

- Health Check: <http://localhost:8080/health>

- CFG Service: <http://localhost:17777>

# Extended Experimental Results

## LLM-based Malware Classification (Supplement) {#sec:appendix_a}

This appendix reports an empirical analysis of LLMs used directly for malware binary classification on 11,690 dynamic-behavior samples (balanced: 5,845 malicious / 5,845 benign), converted from CAPE Sandbox reports to markdown. We evaluate prompt-based and fine-tuned variants of GPT-4o-mini, Mistral (24B), Gemma3 (24B), and Qwen3 (0.6B), and measure F1/Precision/Recall/Accuracy and the positive prediction rate (PPR).

:::: table*
::: tblr
width = , colspec = X$$1.3,l$$ X$$1.1,l$$ X$$0.7,c$$ X$$0.8,c$$ X$$0.8,c$$ X$$0.8,c$$ X$$0.8,c$$ X$$0.8,c$$ X$$0.9,c$$, row1 = font= Model & Method & F1 & Prec & Rec & Acc & FP & FN & PPR\
GPT-4o-mini & Prompt & 0.712 & 0.568 & 0.954 & 0.614 & 4237 & 270 & 83.9%\
Mistral (24B) & Prompt & 0.690 & 0.534 & 0.975 & 0.562 & 4973 & 145 & 91.3%\
Gemma3 (24B) & Prompt & 0.621 & 0.512 & 0.789 & 0.519 & 4392 & 1233 & 77.0%\
Qwen3 (0.6B) & Prompt & 0.491 & 0.785 & 0.357 & 0.630 & 570 & 3758 & 22.7%\
Qwen3 (0.6B) & Fine-tuned & 0.272 & 0.557 & 0.180 & 0.518 & 836 & 4793 & 16.2%\
:::
::::

Findings: (1) Despite moderate F1 scores, LLMs exhibit extreme PPR variance from 16.2% to 91.3% on a perfectly balanced set (ideal 50%), indicating unstable decision boundaries. (2) Fine-tuning Qwen3 degrades both recall (35.7% $\rightarrow$ 18.0%) and F1 (0.491 $\rightarrow$ 0.272), consistent with decision-threshold drift and prototype/canonical-cluster mismatch. These results suggest that generative LLMs are better suited for feature engineering and interpretation rather than direct binary classification under strict deployment constraints.

This appendix presents a concise summary of extended experimental results in a note-style format. Tables are simplified and accompanied by brief interpretations.

## Dataset Splits

Table [$$tab:time_ood_split$$](#tab:time_ood_split){reference-type="ref" reference="tab:time_ood_split"} shown time-OOD evaluates temporal generalization, while Family-OOD assesses generalization to unseen families using Leave-One-Family-Out (LOFO).

[]{#tab:time_ood_split label="tab:time_ood_split"}

::: tblr
width = , colspec = X$$l,m$$ X$$c,m$$ X$$c,m$$ X$$c,m$$ X$$l,m$$, row1 = font=, Subset & Mal & Ben & Total & Usage\
Train & 12,602 & 12,602 & 25,204 & Training\
Gap & 2,464 & 0 & 2,464 & Skipped\
Test & 5,369 & 5,369 & 10,738 & OOD Evaluation\
:::

Note: A balanced 1:1 sampling strategy is employed. A one-month gap is withheld to prevent temporal leakage.

[]{#tab:family_ood_split label="tab:family_ood_split"}

::: tblr
width = , colspec = X$$0.6,l$$ X$$1.2,l$$ X$$1,l$$ X$$1,c$$ X$$1,c$$ X$$1,c$$, row1 = font=, Fold & OOD Family & Train & Val & OOD Test & Ben Test\
& Lumma & 6,876 & 1,712 & 1,814 & 2,540\
2 & Form & 7,632 & 1,900 & 1,342 & 1,897\
3 & Snake & 8,828 & 2,198 & 595 & 892\
4 & Tesla & 8,860 & 2,206 & 575 & 861\
5 & Async & 8,940 & 2,228 & 524 & 652\
6 & Mass & 9,028 & 2,250 & 469 & 605\
7 & Stealc & 9,126 & 2,274 & 408 & 462\
8 & Remcos & 9,170 & 2,284 & 381 & 571\
:::

Note: Each fold excludes the target family from in-distribution data. Dataset scales are comparable across folds.

## Baseline Configurations

Key configurations for each baseline method under a unified experimental setup are summarized below.

[]{#tab:baseline_configs label="tab:baseline_configs"}

::: tblr
width = , colspec = X$$l$$ X$$l$$ X$$l$$, row1 = font=, Method & Core Parameters & Configuration\
MELD & Qwen3-0.6B, L15 & AdamW, LR=5e-5, B=16\
TFIDF-W & maxf=50k, ngram 1--3 & C=1.0\
TFIDF-C & maxf=50k, ngram 3--5 & C=1.0\
BERT & base-uncased, len=512, frozen & LR=2e-5, epochs=3\
BGE & bge-base, len=512, frozen & LR=1e-3, B=32\
W2V & dim=300, window 5, CBOW & epochs=10, C=1.0\
LSTM & hidden=128, layers=2, dropout=0.5 & LR=1e-3, epochs=5\
API2V & dim=128, walk=80, n=10 & window=10, epochs=5\
DA-CFG & hidden=256, GCN, mean & epochs=5\
:::

Note: All methods use the same data splits. No external data is utilized.

## Layer-wise Performance (RQ1)

[]{#tab:layer_performance11 label="tab:layer_performance11"}

::: tblr
width = , colspec = X$$1, l$$ X$$3, l$$ , Aspect & Finding\
Best Layer & Layer L15 achieves the highest Macro-F1 (approx. 99.5%) with lower computational cost compared to full-depth models.\
Early Exit & Mid-layer early exit reduces FLOPs (approx. 46%) and inference time (approx. 32%) while maintaining near-peak accuracy.\
:::

Interpretation: Middle layers provide an optimal balance between performance and efficiency. The deepest layers may over-abstract features for this task.

## Per-family Performance (RQ3)

:::: table*
[]{#tab:per_family_detailed_metrics label="tab:per_family_detailed_metrics"}

::: tblr
width = , colspec = X$$l$$ X$$c$$ X$$c$$ X$$c$$ X$$c$$ X$$c$$ X$$c$$ row1 = font=, Family & & &\
& ID & OOD & ID & OOD & ID & OOD\
AgentTesla & 0.9939 & 0.9954 & 0.9998 & 1.0000 & 0.9957 & 1.0000\
AsyncRAT & 0.9954 & 0.9952 & 0.9999 & 0.9990 & 0.9978 & 0.9844\
Formbook & 0.9918 & 0.9945 & 0.9998 & 1.0000 & 0.9972 & 1.0000\
LummaStealer & 0.9972 & 0.9906 & 1.0000 & 0.9996 & 0.9988 & 0.9917\
:::
::::

[]{#tab:per_family_f1_tpr label="tab:per_family_f1_tpr"}

::: tblr
width = , colspec = X$$1.3,l$$ X$$0.9,l$$ X$$0.9,c$$ X$$1.1,c$$ X$$1.1,c$$, row1 = font=, Family & ID F1 & OOD F1 & ID TPR@0.1% & OOD TPR@0.1%\
AgentTesla & 0.9939 & 0.9883 & 0.9725 & 0.9929\
AsyncRAT & 0.9954 & 0.9758 & 0.9834 & 0.9531\
Formbook & 0.9917 & 0.9911 & 0.9762 & 0.9945\
LummaStealer & 0.9971 & 0.9868 & 0.9951 & 0.9587\
:::

Interpretation: OOD F1 scores show only minor degradation. TPR@0.1% remains high for most families, with larger drops observed in more challenging cases such as AsyncRAT and LummaStealer.

::: tblr
width = , colspec = X$$1.3,l$$ X$$0.9,l$$ X$$0.9,c$$ X$$0.9,c$$ X$$0.9,c$$, row1 = font= Family & ID Precision & OOD Precision & ID Recall & OOD Recall\
AgentTesla & 0.9939 & 0.9810 & 0.9938 & 0.9959\
AsyncRAT & 0.9954 & 0.9658 & 0.9954 & 0.9864\
Formbook & 0.9917 & 0.9858 & 0.9916 & 0.9966\
LummaStealer & 0.9972 & 0.9914 & 0.9971 & 0.9824\
:::

Interpretation: OOD precision tends to decrease slightly, while recall remains high or increases, indicating a marginally more aggressive decision boundary on unseen families.

Interpretation: Accuracy, AUROC, and AUPR are saturated across families. TPR@1% is near perfect for most, confirming robust low-FPR performance, with minor degradation observed in a few families.

# Experimental Reproduction Guide

## Description and Requirements

**Access Methods**: The code repository is [meld-release](https://github.com/meld-project/meld-release), the dataset is [MELD-DS-448](https://huggingface.co/datasets/MeldProject/MELD-DS-448), and the pre-trained model Qwen3-0.6B is automatically downloaded by the code.

**Hardware Dependencies**: CPU recommendation: Intel(R) Xeon(R) Silver 4210R \@2.40GHz or equivalent performance; GPU recommendation: NVIDIA RTX 3080/4080 (12GB+, CUDA compatible); Memory: 32GB (64GB recommended for large-scale experiments); Storage: at least 700GB to accommodate data and models.

**Software Dependencies**: Tested on Ubuntu 22.04 LTS with Python 3.13+ (Ubuntu 24.04 LTS and higher stable versions, as well as macOS, are also compatible). Main components include:

- Python 3.13+

- PyTorch 2.8.0 (CUDA 12.8+)

- Transformers 4.55.4

- HuggingFace Hub 0.34.4

- Tokenizers 0.21.4

- SentencePiece 0.2.1

- UV (latest version)

- Scientific computing libraries: NumPy 2.3.2, Pandas 2.3.2, Scikit-learn 1.7.1, SciPy 1.16.1

- DuckDB 1.3.2

## Environment Configuration

``` {.bash language="bash"}
# 1. Install UV package manager
curl -LsSf https://astral.sh/uv/install.sh | sh

# 2. Clone repository and sync dependencies
git clone https://github.com/meld-project/meld-release
cd meld-release
uv sync

# 3. Verify environment configuration
uv run python -c "import torch, transformers; print('Environment configured successfully')"
```

## Experimental Workflow

After completing the environment setup, execute in the following order:

1.  **Model Preparation**: Automatically download Qwen3-0.6B, approximately 1.2GB

2.  **Data Preprocessing**: Obtain from HuggingFace and convert to required format

3.  **System Verification**: Run integrity check scripts

4.  **Experiment Execution**: Run Time-OOD and Family-OOD detection sequentially

5.  **Results Analysis**: Generate metrics and visualizations

Detailed commands and parameters are available in `Experiment.md`.

![LLama2-7B vs Qwen3-0.6B](pdfs/11111111111111111111111.png){#fig:lla vs qwen width="\\textwidth"}

## Main Claims

- **(C1)** The system can extract semantic features from malware behavior reports and generate high-quality representation vectors using Qwen3-0.6B (verified by E1, E2)

- **(C2)** Traditional methods show significant performance degradation in OOD scenarios, while MELD can effectively detect temporal out-of-distribution and family out-of-distribution samples (verified by E3, E4)

- **(C3)** The code can reproduce the complete workflow described in the paper, training and evaluating OOD detection models and generating the metrics reported in the paper (verified by E5, E6)

- **(C4)** The system possesses scalability and robustness, capable of processing large-scale data and outputting detailed analysis reports (verified by E7)

## Evaluation

Please verify the above claims through the following experiments. Specific commands should follow `Experiment.md`.

### Experiment (E1): Environment Verification and Model Loading

**Objective**: Verify environment and Qwen3-0.6B loading

**Operation**: Run environment detection scripts to confirm PyTorch/CUDA and model files

**Verification Points**: Dependencies correctly installed, model can be properly initialized

### Experiment (E2): Feature Extraction Function Verification

**Objective**: Verify the complete pipeline from CAPE reports to vector representations

**Operation**: Run system verification scripts covering the extraction pipeline

**Verification Points**: Can process CAPE reports and generate valid high-dimensional vectors

### Experiment (E3): Temporal Out-of-Distribution Detection

**Objective**: Evaluate generalization across temporal periods

**Operation**: Run time-OOD with temporal train/test splits

**Verification Points**: Report AUROC, AUPR, F1, and other temporal OOD metrics

### Experiment (E4): Family Out-of-Distribution Detection

**Objective**: Evaluate detection capability on unseen families

**Operation**: Run Family-OOD using single families as test sets

**Verification Points**: Detection effectiveness and robustness on completely new families

### Experiment (E5): Batch Family Comparison Experiments

**Objective**: Generate comprehensive comparison across 8 major families

**Operation**: Run batch Family-OOD and aggregate statistics

**Verification Points**: Obtain metrics and statistics consistent with paper tables/figures

### Experiment (E6): Advanced OOD Evaluation (Layer Selection and Ensemble)

**Objective**: Optimize OOD detection based on hierarchical feature selection and layer ensemble

**Operation**: Run `src/meld/ood_eval.py`, first automatically select the best intermediate layer (LEC+PLR) based on Macro-F1 on ID train/val sets, then compute MSP/Energy/Mahalanobis scores (including PCA and layer ensemble within specified layer ranges), and perform threshold calibration using TPR@95% or maximum F1 on validation sets

**Verification Points**: Report AUROC, AUPR, FPR@95TPR, F1, and other metrics on test sets

### Experiment (E7): System Robustness Testing

**Objective**: Verify stability under different data scales and configurations

**Operation**: Compare results by changing sample sizes and other settings

**Verification Points**: Result consistency and reliability across different scale scenarios

## Expected Runtime

Quick verification: approximately 2 hours (E1/E2/E4 single family); Complete reproduction: approximately 6--8 hours (including all batch experiments); Minimal verification: approximately 1 hour (system functionality only).

## Technical Key Points and Considerations

### Core Technical Architecture

The data pipeline follows \"CAPE JSON → Structured Markdown → Semantic Vectors\". Feature extraction employs Qwen3-0.6B, OOD detection covers temporal and family dimensions, and evaluation integrates multiple metrics including AUROC, AUPR, and F1.

### Important Technical Reminders

#### Data Preparation

The repository includes sample data for quick experiments (approximately 25GB when extracted); CAPE JSON files need to be extracted according to specified directory structure; malicious samples are grouped by family, benign samples are placed flat; data conversion stage requires approximately 700GB disk space.

#### Model Configuration

Qwen3-0.6B is automatically downloaded on first run (approximately 1.2GB); CUDA 12.8+ is recommended for optimal performance.

#### Experiment Execution

GPU is recommended for batch experiments; `--max_samples` is convenient for quick verification; complete experiments should be executed in stages (6--8 hours).

#### Result Verification

JSON contains detailed numerical values, Markdown provides visualizations, and summary reports support multi-family comparisons.
