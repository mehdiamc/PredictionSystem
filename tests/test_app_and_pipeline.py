"""
Automated Unit & Integration Tests for the PFA Academic Performance Prediction System.
Covers data loading, preprocessing, input validation, end-to-end inference, and latency (< 3s).
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.data_loader import load_raw_dataset, get_dataset_summary
from src.preprocessing import categorize_grade, build_cleaned_dataset, prepare_features
from src.inference import validate_student_input, predict_student_performance, MODELS_DIR


def make_valid_student(include_grades: bool = False) -> dict:
    sample = {
        "school": "GP",
        "sex": "F",
        "age": 17,
        "address": "U",
        "famsize": "GT3",
        "Pstatus": "T",
        "Medu": 4,
        "Fedu": 3,
        "Mjob": "services",
        "Fjob": "other",
        "reason": "course",
        "guardian": "mother",
        "traveltime": 1,
        "studytime": 3,
        "failures": 0,
        "schoolsup": "no",
        "famsup": "yes",
        "paid": "no",
        "activities": "yes",
        "nursery": "yes",
        "higher": "yes",
        "internet": "yes",
        "romantic": "no",
        "famrel": 4,
        "freetime": 3,
        "goout": 2,
        "Dalc": 1,
        "Walc": 1,
        "health": 5,
        "absences": 2,
    }
    if include_grades:
        sample["G1"] = 15.0
        sample["G2"] = 16.0
    return sample


class TestPipelineAndApp(unittest.TestCase):
    def test_raw_data_integrity(self):
        df = load_raw_dataset("mat")
        summary = get_dataset_summary(df)
        self.assertEqual(summary["n_rows"], 395)
        self.assertEqual(summary["n_columns"], 33)
        self.assertEqual(summary["missing_values_total"], 0)
        self.assertEqual(summary["duplicate_rows"], 0)

    def test_grade_categorization_thresholds(self):
        self.assertEqual(categorize_grade(0), "faible")
        self.assertEqual(categorize_grade(9.9), "faible")
        self.assertEqual(categorize_grade(10.0), "moyen")
        self.assertEqual(categorize_grade(13.9), "moyen")
        self.assertEqual(categorize_grade(14.0), "élevé")
        self.assertEqual(categorize_grade(20.0), "élevé")

    def test_no_data_leakage_in_early_features(self):
        df_raw = load_raw_dataset("mat")
        df_cleaned = build_cleaned_dataset(df_raw)
        X_early, y_early, _ = prepare_features(df_cleaned, include_period_grades=False, scale_numerical=False)
        self.assertNotIn("G1", X_early.columns)
        self.assertNotIn("G2", X_early.columns)
        self.assertNotIn("G3", X_early.columns)
        self.assertEqual(len(X_early), len(y_early))

    def test_validation_accepts_valid_student(self):
        ok, errs = validate_student_input(make_valid_student(include_grades=False), include_period_grades=False)
        self.assertTrue(ok)
        self.assertEqual(errs, [])

    def test_validation_rejects_empty_and_out_of_range(self):
        ok_empty, errs_empty = validate_student_input({})
        self.assertFalse(ok_empty)
        self.assertTrue(len(errs_empty) > 0)

        bad_age = make_valid_student()
        bad_age["age"] = 10
        ok_age, errs_age = validate_student_input(bad_age)
        self.assertFalse(ok_age)
        self.assertTrue(any("age" in e for e in errs_age))

        bad_abs = make_valid_student()
        bad_abs["absences"] = -3
        ok_abs, errs_abs = validate_student_input(bad_abs)
        self.assertFalse(ok_abs)
        self.assertTrue(any("absences" in e for e in errs_abs))

        bad_cat = make_valid_student()
        bad_cat["Mjob"] = "unknown_job"
        ok_cat, errs_cat = validate_student_input(bad_cat)
        self.assertFalse(ok_cat)
        self.assertTrue(any("Mjob" in e for e in errs_cat))

        bad_grade = make_valid_student(include_grades=True)
        bad_grade["G1"] = 22
        ok_grade, errs_grade = validate_student_input(bad_grade, include_period_grades=True)
        self.assertFalse(ok_grade)
        self.assertTrue(any("G1" in e for e in errs_grade))

    def test_model_artifacts_exist(self):
        self.assertTrue(os.path.exists(os.path.join(MODELS_DIR, "best_model_early.joblib")))
        self.assertTrue(os.path.exists(os.path.join(MODELS_DIR, "best_model_full.joblib")))
        self.assertTrue(os.path.exists(os.path.join(MODELS_DIR, "model_metadata.json")))

    def test_end_to_end_prediction_early_and_latency(self):
        res = predict_student_performance(make_valid_student(), scenario="early")
        self.assertIn(res["predicted_class"], [0, 1, 2])
        prob_sum = sum(res["probabilities"].values())
        self.assertAlmostEqual(prob_sum, 1.0, places=2)
        self.assertLess(res["inference_time_ms"], 3000.0)

    def test_end_to_end_prediction_full_scenario(self):
        res = predict_student_performance(make_valid_student(include_grades=True), scenario="full")
        self.assertEqual(res["predicted_class"], 2)  # G1=15, G2=16 -> should predict Élevé (2)
        prob_sum = sum(res["probabilities"].values())
        self.assertAlmostEqual(prob_sum, 1.0, places=2)
        self.assertLess(res["inference_time_ms"], 3000.0)

    def test_prediction_raises_on_invalid_input(self):
        bad = make_valid_student()
        bad["failures"] = 99
        with self.assertRaises(ValueError):
            predict_student_performance(bad, scenario="early")


if __name__ == "__main__":
    unittest.main(verbosity=2)
