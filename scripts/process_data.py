import argparse
from pathlib import Path

import pandas as pd


DATA_DIR = Path(__file__).resolve().parents[1] / "data"
TITLE_CODES = {"Mr": 0, "M": 0, "Mrs": 1, "Mme": 1, "Master": 2, "Miss": 3, "Ms": 3, "Mlle": 3}


def process_data(data: pd.DataFrame) -> pd.DataFrame:
    retained = [column for column in ("PassengerId", "Survived") if column in data]
    result = data[retained].copy()
    names = data["Name"].str.extract(r"^\s*(?P<Surname>[^,]+),\s*(?P<Title>[^.]+)\.\s*(?P<GivenNames>.*)$")
    result["Title"] = names["Title"].str.strip().map(TITLE_CODES).fillna(4).astype(int)
    result["Sex"] = data["Sex"].map({"male": 0, "female": 1}).astype(int)
    result["PassengerClass"] = data["Pclass"].map({1: 0, 2: 1, 3: 2}).astype(int)
    result["FamilySize"] = 1 + data["SibSp"] + data["Parch"]
    result["Age"] = data["Age"].astype(float)
    result["Fare"] = data["Fare"].astype(float)
    result["Embarked"] = data["Embarked"].map({"C": 0, "S": 1, "Q": 2}).astype("Int64")
    result["NumCabins"] = data["Cabin"].fillna("").str.split().map(lambda cabins: len(set(cabins))).astype(int)

    names["Surname"] = names["Surname"].str.strip()
    names["GivenNames"] = names["GivenNames"].str.replace(r"\s*\(.*\)", "", regex=True).str.strip()
    names["Sex"] = data["Sex"]
    groups = names.groupby(["Surname", "GivenNames"])
    result["SpouseOnboard"] = (
        groups["Sex"].transform("size").eq(2)
        & groups["Sex"].transform("nunique").eq(2)
        & data["Sex"].isin(["male", "female"])
    ).astype(int)
    return result


def save_processed(data: pd.DataFrame, source: Path) -> Path:
    suffix = 0
    while True:
        number = f"_{suffix}" if suffix else ""
        output = source.with_name(f"{source.stem}_processed{number}.pkl")
        try:
            with output.open("xb") as handle:
                data.to_pickle(handle)
            return output
        except FileExistsError:
            suffix += 1


def main() -> None:
    parser = argparse.ArgumentParser(description="Process a Titanic CSV from the data directory.")
    parser.add_argument("filename", help="train.csv or test.csv")
    args = parser.parse_args()
    if args.filename not in {"train.csv", "test.csv"}:
        parser.error("filename must be train.csv or test.csv")
    source = DATA_DIR / args.filename
    if not source.is_file():
        parser.error(f"file does not exist: {source}")
    output = save_processed(process_data(pd.read_csv(source)), source)
    print(output)


if __name__ == "__main__":
    main()
