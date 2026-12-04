from sklearn.model_selection import train_test_split
import pandas as pd


def data_setting(NOM_DATA):
    if NOM_DATA == "données brutes":
        data = pd.read_csv('data/cupid_algorithm_dataset.csv',)
        y = data["compatible"]
        x = data.drop(columns=[
                "compatible",
                "age_difference",
                "relationship_longevity_months",
                "pair_id",])
        x = pd.get_dummies(x)
        x_train, x_test, y_train, y_test  = train_test_split(x, y, test_size=0.25, random_state=42)
        return x_train, x_test, y_train, y_test

    if NOM_DATA == "différences (1 pareille 0, diffréents)" :
        data = pd.read_csv('differences/cupid_differences_A_B.csv',)
        y = data["compatible"]
        x = data.drop(columns=[
                "compatible",
                "education_difference",
                "career_ambition_difference",
                "openness_difference",
                "extraversion_difference",
                "agreeableness_difference",
                "conscientiousness_difference",
                "chronotype_difference",
                "spontaneity_difference",
                "emotional_expressiveness_difference",])
        x = pd.get_dummies(x)
        x_train, x_test, y_train, y_test  = train_test_split(x, y, test_size=0.25, random_state=42)
        return x_train, x_test, y_train, y_test

    if NOM_DATA == "différences + tuples brute" :
        data = pd.read_csv('differences/cupid_differences_A_B_4.csv',)
        y = data["compatible"]
        x = data.drop(columns=["compatible","pair_id",])
        x = pd.get_dummies(x)
        x_train, x_test, y_train, y_test  = train_test_split(x, y, test_size=0.25, random_state=42)
        return x_train, x_test, y_train, y_test

    if NOM_DATA == "différences + tuples rangés" :
        data = pd.read_csv('differences/cupid_differences_A_B_9.csv',)
        y = data["compatible"]
        x = data.drop(columns=["compatible","pair_id",])
        x = pd.get_dummies(x)
        x_train, x_test, y_train, y_test  = train_test_split(x, y, test_size=0.25, random_state=42)
        return x_train, x_test, y_train, y_test

    if NOM_DATA == "différences + moyenne + tuples rangés" :
        data = pd.read_csv('differences/cupid_differences_A_B_8.csv',)
        y = data["compatible"]
        x = data.drop(columns=["compatible","pair_id",])
        x = pd.get_dummies(x)
        x_train, x_test, y_train, y_test  = train_test_split(x, y, test_size=0.25, random_state=42)
        return x_train, x_test, y_train, y_test