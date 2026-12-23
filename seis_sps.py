""" """

import datetime
from pathlib import Path
import pandas as pd

from seis_settings import DATABASE, DATA_FILES_SPS
from seis_sps_database import SpsDb

base_name = Path(
    "D:/OneDrive/Work/AdTerra/Khlieseia 2026/06 QC/sps/swath_1_81_final.r"
).with_suffix("")


class Sps:
    def __init__(self):
        self.sps_db = SpsDb()
        self.table_r = "sps_r"
        self.table_s = "sps_s"
        self.table_x = "sps_x"
        self.sps_base_folder = Path(DATA_FILES_SPS)
        self.rcv_suffix = ".r01"
        self.src_suffix = ".s01"
        self.x_suffix = ".x01"

    def parse_sps_rcv(self, sps_rcv_file) -> pd.DataFrame:
        with open(sps_rcv_file, mode="rt") as file:
            lines = file.readlines()

        rcv_dict = {
            "type": [],
            "line": [],
            "point": [],
            "p_index": [],
            "p_code": [],
            "easting": [],
            "northing": [],
            "elevation": [],
            "time_break": [],
        }
        for line in lines:
            if line[0] != "R":
                continue

            if (p_code := line[24:26].strip()) == "KL":
                continue

            rcv_dict["type"].append(line[0:1])
            rcv_dict["line"].append(float(line[1:11]))
            rcv_dict["point"].append(float(line[11:21]))
            rcv_dict["p_index"].append(int(line[23:24]))
            rcv_dict["p_code"].append(p_code)
            rcv_dict["easting"].append(float(line[46:55]))
            rcv_dict["northing"].append(float(line[55:65]))
            rcv_dict["elevation"].append(
                (float(line[65:71]) if line[65:71].replace(" ", "") else 0.0)
            )
            rcv_dict["time_break"].append(line[71:80])

        rcv_df = pd.DataFrame(rcv_dict)
        return rcv_df

    def parse_sps_src(self, sps_src_file) -> pd.DataFrame:
        with open(sps_src_file, mode="rt") as file:
            lines = file.readlines()

        src_dict = {
            "type": [],
            "line": [],
            "point": [],
            "p_index": [],
            "p_code": [],
            "easting": [],
            "northing": [],
            "elevation": [],
            "time_break": [],
        }
        for line in lines:
            if line[0] != "S":
                continue

            p_index = int(line[23:24])
            if (p_code := line[24:26].strip()) == "KL":
                continue

            src_dict["type"].append(line[0:1])
            src_dict["line"].append(float(line[1:11]))
            src_dict["point"].append(float(line[11:21]))
            src_dict["p_index"].append(p_index)
            src_dict["p_code"].append(p_code)
            src_dict["easting"].append(float(line[46:55]))
            src_dict["northing"].append(float(line[55:65]))
            src_dict["elevation"].append(
                (float(line[66:71]) if line[65:71].replace(" ", "") else 0.0)
            )
            src_dict["time_break"].append(line[71:80])

        src_df = pd.DataFrame(src_dict)
        return src_df

    def parse_sps_x(self, sps_x_file) -> pd.DataFrame:
        with open(sps_x_file, mode="rt") as file:
            lines = file.readlines()

        x_dict = {
            "type": [],
            "ffid": [],
            "src_line": [],
            "src_point": [],
            "src_index": [],
            "chan_start": [],
            "chan_end": [],
            "chan_incr": [],
            "rcv_line": [],
            "rcv_point_start": [],
            "rcv_point_end": [],
            "rcv_index": [],
            "tb": [],
        }
        for line in lines:
            if line[0] != "X":
                continue

            x_dict["type"].append(line[0:1])
            x_dict["ffid"].append(ffid if (ffid := int(line[7:15])) > 0 else None)
            x_dict["src_line"].append(float(line[17:27]))
            x_dict["src_point"].append(float(line[27:37]))
            x_dict["src_index"].append(int(line[37:38]))
            x_dict["chan_start"].append(int(line[38:43]))
            x_dict["chan_end"].append(int(line[43:48]))
            x_dict["chan_incr"].append(int(line[48:49]))
            x_dict["rcv_line"].append(float(line[49:59]))
            x_dict["rcv_point_start"].append(float(line[59:69]))
            x_dict["rcv_point_end"].append(float(line[69:79]))
            x_dict["rcv_index"].append(int(line[79:80]))
            x_dict["tb"].append(tb if (tb := line[80:120].strip("\n")) != "" else None)

        x_df = pd.DataFrame(x_dict)
        return x_df

    def save_dataframe(self, df: pd.DataFrame, filename: Path):
        df.to_parquet(filename)

    def project_sps(self):
        sps_r_file = base_name.with_suffix(".R")
        rcv_df = self.parse_sps_rcv(sps_r_file)
        self.save_dataframe(rcv_df, Path("data_files/sps_r.parquet"))
        self.sps_db.dataframe_to_db(self.table_r, rcv_df)
        sps_s_file = base_name.with_suffix(".S")
        src_df = sps.parse_sps_src(sps_s_file)
        self.save_dataframe(src_df, Path("data_files/sps_s.parquet"))
        self.sps_db.dataframe_to_db(self.table_s, src_df)
        sps_x_file = base_name.with_suffix(".X")
        x_df = sps.parse_sps_x(sps_x_file)
        self.save_dataframe(x_df, Path("data_files/sps_x.parquet"))
        self.sps_db.dataframe_to_db(self.table_x, x_df)

    def update_sps_r(self):
        self.sps_db.create_table_sps_r_files()
        self.sps_db.create_table_sps_r()
        for filename in self.sps_base_folder.glob("*.*"):
            if not filename.is_file() or filename.suffix.lower() != self.rcv_suffix:
                continue

            sps_file = {}
            sps_file["file_name"] = filename.name
            sps_file["file_date"] = datetime.datetime.fromtimestamp(
                filename.stat().st_mtime
            )
            sps_file["block_name"] = None
            file_id = self.sps_db.update_sps_r_file(sps_file)
            if file_id != -1:
                print(f"process file name: {filename} ...", end="")
                sps_r_df = self.parse_sps_rcv(filename)
                self.sps_db.update_sps_r(file_id, sps_r_df)

    def update_sps_s(self):
        self.sps_db.create_table_sps_s_files()
        self.sps_db.create_table_sps_s()
        for filename in self.sps_base_folder.glob("*.*"):
            if not filename.is_file() or filename.suffix.lower() != self.src_suffix:
                continue

            sps_file = {}
            sps_file["file_name"] = filename.name
            sps_file["file_date"] = datetime.datetime.fromtimestamp(
                filename.stat().st_mtime
            )
            sps_file["block_name"] = None
            file_id = self.sps_db.update_sps_s_file(sps_file)
            if file_id != -1:
                print(f"process file name: {filename} ...", end="")
                sps_s_df = self.parse_sps_src(filename)
                self.sps_db.update_sps_s(file_id, sps_s_df)

    def update_sps_x(self):
        self.sps_db.create_table_sps_x_files()
        self.sps_db.create_table_sps_x()
        for filename in self.sps_base_folder.glob("*.*"):
            if not filename.is_file() or filename.suffix.lower() != self.x_suffix:
                continue

            sps_file = {}
            sps_file["file_name"] = filename.name
            sps_file["file_date"] = datetime.datetime.fromtimestamp(
                filename.stat().st_mtime
            )
            sps_file["block_name"] = None
            file_id = self.sps_db.update_sps_x_file(sps_file)
            if file_id != -1:
                print(f"process file name: {filename} ...", end="")
                sps_x_df = self.parse_sps_x(filename)
                self.sps_db.update_sps_x(file_id, sps_x_df)


if __name__ == "__main__":
    sps = Sps()
    # sps.project_sps()
    sps.update_sps_r()
    sps.update_sps_s()
    sps.update_sps_x()
