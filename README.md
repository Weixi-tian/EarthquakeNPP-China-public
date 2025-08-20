# EarthquakeNPP-China-public
This release supports the reproducibility of the study 'Can Seismological Knowledge Improve Neural Spatiotemporal Point Processes for Earthquake Forecasting?'

We forked the EarthquakeNPP from https://github.com/ss15859/EarthquakeNPP and add a new dataset in southwest China.

EarthquakeNPP is an expanding collection of benchmark datasets designed to facilitate testing of Neural Point Processes (NPPs) on earthquake data. The datasets are accompanied by an implementation of the Epidemic-Type Aftershock Sequence (ETAS) model, currently considered the benchmark forecasting model in the seismology community. Derived from publicly available raw data, these datasets undergo processing and configuration to support forecasting experiments relevant to stakeholders in seismology. The datasets cover various regions of California, representing typical forecasting zones and the data commonly available to forecast issuers. Several datasets include much smaller magnitude earthquakes thanks to modern algorithms for detection and dense seismic networks.


## Setup 

1. Clone the repository and its submodules:
  ```bash
  git clone --recurse-submodules https://github.com/Weixi-tian/EarthquakeNPP-China-public
  ```
2. Navigate to the cloned directory:
  ```bash
  cd EarthquakeNPP-China-public
  ```
3. Create the conda environment:
  ```bash
  conda env create -f environment.yml
  ```
4. Activate the conda environment:
  ```bash
  conda activate earthquakeNPP_CHINA
  ```
## Dataset

### [CENC Ms3.0](https://github.com/Weixi-tian/EarthquakeNPP-CHINA/blob/main/Datasets/CENC/data/raw/20240509_china3ms.csv)
### [CENC ML0.0](https://github.com/Weixi-tian/EarthquakeNPP-China-public/blob/main/Datasets/CENC/data/raw/CSES_0.csv)
The raw Catalog with Ms>3.0 and ML>0.0 is provided by China Earthquake Network Center.



## Experiments
### [ETAS](https://github.com/Weixi-tian/EarthquakeNPP-China-public/tree/main/Experiment/ETAS)


EarthquakeNPP facilitates the benchmarking of NPP models against the ETAS model, a spatio-temporal Hawkes process used for operational earthquake forecasting by government agencies in [California](https://pubs.geoscienceworld.org/ssa/srl/article-abstract/91/3/1567/582898/Operational-Earthquake-Forecasting-during-the-2019?redirectedFrom=fulltext), [New-Zealand](https://db.nzsee.org.nz/2017/O3C.4_Christophersen.pdf), [Italy](https://www.earth-prints.org/bitstream/2122/16524/1/Operational%20Earthquake%20Forecasting%20in%20Italy%20validation%20after%2010%20yr%20of%20operativity.pdf), [Japan](https://www.researchgate.net/publication/328643801_Implementation_of_a_Real-Time_System_for_Automatic_Aftershock_Forecasting_in_Japan) and [Switzerland](https://pubs.geoscienceworld.org/ssa/bssa/article/doi/10.1785/0120240007/644286/suiETAS-Developing-and-Testing-ETAS-Based). It is implemented in the [`etas`](https://github.com/lmizrahi/etas) python package.

For all experiments run,
  ```bash
  cd Experiments/ETAS/
  python invert_etas.py [dataset]
  python predict_etas.py [dataset]
  ```
Where `[dataset]` is one of `CENC12|CENC14|CENC16|...|CENC40`. These configures can be found at [CSEP_COLLECTION_REGION](https://github.com/Weixi-tian/EarthquakeNPP-China-public/tree/main/Experiment/ETAS/config/CSEP_COLLECTION_REGION).

The ouput of ETAS can be found directly at [output_data-CENC](https://github.com/Weixi-tian/EarthquakeNPP-China-public/tree/main/Experiment/ETAS/output_data_CENC)

### [Deep-STPP](https://github.com/Weixi-tian/EarthquakeNPP-China-public/tree/main/Experiment/AutoSTPP)

A NPP that constructs a non parametric space-time intensity function governed by a deep latent process ([Zhou et al., 2022](https://arxiv.org/pdf/2112.06351)).

For all experiments run,
  ```bash
  cd Experiments/AutoSTPP_combined_all_model/
  make run_stpp_earthquakeNPP config = example 
  ```
Where all configure files can be found at [CSEP_COLLECTION_REGION](https://github.com/Weixi-tian/EarthquakeNPP-China-public/tree/main/Experiment/AutoSTPP/configs/CSEP_COLLECTION_REGION).

For the name of configure, for instance, M25_n_mag_n_bg_temporal(exp)_spatial(gaussian)_len20_CENC_deep_stpp_seed_1553_auxiliary represent using magnitude above M2.5, do not use magnitude information and background information, use exponential temporal kernel and 2Dgaussian kernel, sequence length as 20, seed as 1553, using auxiliary period data for traning, respectively.

Due to GitHub storage limits, DeepSTPP output files are hosted at: /Experiment/AutoSTPP/data/data_from_HPC in our [Zenodo repository](https://zenodo.org/records/16745818)

- **[License:](https://github.com/Rose-STL-Lab/AutoSTPP?tab=MIT-1-ov-file)** The MIT License (MIT), Copyright (c) 2022, Zihao Zhou
- **Credit:** Zhou, Z., Yang, X., Rossi, R., Zhao, H., & Yu, R. (2022, May). Neural point process for learning spatiotemporal event dynamics. In Learning for Dynamics and Control Conference (pp. 777-789). PMLR.

### [Poisson](https://github.com/Weixi-tian/EarthquakeNPP-China-public/tree/main/Experiment/Poisson)

We use a homogeneous Poisson baseline. The area of  'China_collection_region' and 'ComCat' can be found at the output of ETAS, for example : [area of China_collection_region](https://github.com/Weixi-tian/EarthquakeNPP-China-public/blob/main/Experiment/ETAS/output_data_CENC/CSEP_COLLECTION_REGION/14/parameters_0.json).

## Plotting

All Figures in the paper can be reproduced via [Plot.ipynb](https://github.com/Weixi-tian/EarthquakeNPP-China-public/blob/main/Plot/Plot.ipynb)


