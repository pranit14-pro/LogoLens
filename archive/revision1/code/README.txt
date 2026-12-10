Logo positioning model - how to run
====================================
Requirements: Python 3.10+, then:  pip install python-docx pillow numpy pandas scikit-learn scikit-image opencv-python scipy

Put Logo_images.docx in this folder, then run in order:
  python step1_extract_split.py Logo_images.docx   -> logos/, brands.csv (industries + 70/30 split)
  python step2_attributes.py                       -> attributes.csv (9 attribute items)
  python step3_model.py                            -> model_fit.csv, model_weights.csv, predictions.csv,
                                                      survey_pairs.csv (2 survey + 1 backup pair per industry),
                                                      pair_images/
After the survey, save responses as human_responses.csv
(columns: respondent_id, pair_id, parameter, choice; choice = A, B or C for Cannot say) and run:
  python step4_compare_with_humans.py              -> agreement_summary.csv, agreement_by_question.csv

ai_rater_scores.csv holds the AI-rater scores (training logos: 4 parameters, plus Modernity used
only for the parameter test; all logos: descriptiveness). To use a different rater, replace that file.
optional_clip_descriptiveness.py computes descriptiveness with CLIP (run in Google Colab; needs internet).
