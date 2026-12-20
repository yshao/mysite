---
{"title": "Work Experience in Massachusetts", "description": "My work experience prior to PhD.", "date": "2022-05-18", "categories": ["data science", "misc"], "type": "post"}
---

## Clinical Data Animation Center - MGH

I worked at Mass General Hospital Neurology Department in a clinical data analytics group (CDAC - clinical data animation center) with PI neurologist Dr. Brandon Westover where neurophysiology/computational neuroscience/clinical science intersect. Working at CDAC gave me the opportunity to interact with physicians, postdocs, and biomedical analysts with specialized knowledge of the dynamical system of human brain physiology. Find machine learning/deep learning models that work well, it involves the curation of data to get concept representations learned from clinical data, forming a database of metadata. This compositional data concept system can be harnessed to build machine learning algorithms for many detection and prediction of degenerative states of the brain physiology and medical informatics. My typical projects involve wrangling multimodal data source ranging from waveforms like EEG/EKG, clinical timeseries like labs/vitals, sequentially updated physician notes, and preparing them into research-ready data through data cleaning, interrogating data statistics, rule-based label harvesting, data pattern classification with models, and discovering data correlation through predictive modeling and data exploration. Projects I have been involved in include but are not limited to - Prediction of the onset of sepsis with streaming electronic health records. - Large-scale visualization of Spatio-temporal patterns from seizure burden data. - Delirium predictive analytics on electronic health records. - Big data analytics on EEG processing. - Automated Surveillance for Ventilator-Associated Events.

Professional data science competition include this one [EEG Report to Recordings Matching and Text Mining](https://education.dellemc.com/content/dam/dell-emc/documents/en-us/2018KS_Tony-EEG_Report_to_Recordings_Matching_and_Text_Mining.pdf)

## Large Scale tSNE Map

Working at MGH is such an extraordinary opportunity. The CDAC group has what would be the largest database of EEG showing interesting seizure patterns. A book that was published based on this work is now on Amazon Book

The earliest attempt to curate 100 patients was pretty challenging, since there’s a lot of data variabilities. Data reduction and dimensional reduction techniques were needed to just get to the clustering stage for unsupervised learning.

The 2nd stage became a semi-supervised learning project with improved approaches to curate data. Still, data volume made the project hard. In the second, the features seem to have been over-engineered and constrained. The parametric approach is learned network inference and hard to get right since the map is keep changing on a large-scale.

[Website](https://cdac.mgh.harvard.edu/)

## Sepsis-onset Detection

time-sensitive detection for near-time application

Predictive algorithm becomes policy relevant what it’s also predicting the onset, not just the category. This makes it relevant for interventional study.

This collaboration investigates the deployment of sepsis onset detection within ICU. Sepsis is a common precursor to neurological disorders. The early detection of its onset could provide opportunity for intervention within ICU healthcare.

To train the deep learning algorithm for the detection, I prepared a cohort of 7800 patients found within ICU with sepsis condition as determined by the Sepsis-III definition published by the Center for Disease Control (CDC). Then working with the clinical informatics group at Emory to develop a model that predicts the onset of sepsis.

The project introduces the importance of temporal context. For example, antibiotics medications are frequently given to patients within ICU, however, if antibiotics are given with certain number of times over 3 days when followed by microbiology culture test, then the medication was for sepsis treatment.

[Website](https://drive.hhs.gov/solvingsepsis.html)

## CDAC Workshops

I was a organizer and main work leader in a series of workshop to introduce clinical researchers to big data analytics workflow. Work was in collaboration with Manohar Ghanta and Moura Valdery whom was a brain health contributor at the time.

sanitized (deidentification applied) [Big Data Analytics Workshop](https://docs.google.com/presentation/d/1Q45tsaPYzTDs5cW3FkX26OkkuiA3K9Nq/edit?usp=sharing&ouid=101489133791778609187&rtpof=true&sd=true)

[Workshop 1](https://docs.google.com/presentation/d/1rz72LBZZ-gt_CGk_8IS4G-8DXar4lXB1/edit?usp=share_link&ouid=101489133791778609187&rtpof=true&sd=true)

[Workshop 2](https://docs.google.com/presentation/d/18sAd609dcV48GYIAIEScjqAzYt0krWNj/edit?usp=share_link&ouid=101489133791778609187&rtpof=true&sd=true)

[Workshop 3](https://docs.google.com/presentation/d/1xdbfzSNvm_Y2xBrqVdqnfCEgx3JenC6I/edit?usp=share_link&ouid=101489133791778609187&rtpof=true&sd=true)

[Workshop 4](https://docs.google.com/presentation/d/1RtFQRULnNA54MfntCrWerUsOdkLsC2nz/edit?usp=share_link&ouid=101489133791778609187&rtpof=true&sd=true)
