import numpy as np
import pandas as pd
from shapely.geometry import Point
from sqlalchemy import create_engine
import seis_utils
from seis_settings import DATABASE, EPSG_PROJECT
from seis_database import DbUtils


class SpsDb:
    db_uri = "".join(["sqlite:///", str(DATABASE)])
    engine = create_engine(db_uri)

    table_sps_files = "sps_files"
    table_sps_r = "sps_r_production"
    table_sps_s = "sps_s_production"
    table_sps_x = "sps_x_production"
    table_sps_r_files = "sps_r_files"
    table_sps_s_files = "sps_s_files"
    table_sps_x_files = "sps_x_files"

    def dataframe_to_db(cls, table: str, df: pd.DataFrame):
        df.to_sql(name=table, con=cls.engine, if_exists="replace", index=False)

    @classmethod
    def create_database(cls):
        DbUtils().create_database()

    @classmethod
    @DbUtils.connect
    def delete_table_sps_r(cls, cursor):
        sql_string = f"DROP TABLE {cls.table_sps_r};"
        cursor.execute(sql_string)
        print(f"delete table {cls.table_sps_r}")

    @DbUtils.connect
    def delete_table_sps_s(cls, cursor):
        sql_string = f"DROP TABLE {cls.table_sps_s};"
        cursor.execute(sql_string)
        print(f"delete table {cls.table_sps_s}")

    @DbUtils.connect
    def delete_table_sps_x(cls, cursor):
        sql_string = f"DROP TABLE {cls.table_sps_x};"
        cursor.execute(sql_string)
        print(f"delete table {cls.table_sps_x}")

    @classmethod
    @DbUtils.connect
    def create_table_sps_r_files(cls, cursor):
        sql_string = (
            f"CREATE TABLE {cls.table_sps_r_files} ("
            f"id INTEGER PRIMARY KEY, "
            f"file_name VARCHAR(100), "
            f"file_date TIMESTAMP, "
            f"block_name VARCHAR(10));"
        )
        cursor.execute(sql_string)
        print(f"create table {cls.table_sps_r_files}")

    @classmethod
    @DbUtils.connect
    def create_table_sps_s_files(cls, cursor):
        sql_string = (
            f"CREATE TABLE {cls.table_sps_s_files} ("
            f"id INTEGER PRIMARY KEY, "
            f"file_name VARCHAR(100), "
            f"file_date TIMESTAMP, "
            f"block_name VARCHAR(10));"
        )
        cursor.execute(sql_string)
        print(f"create table {cls.table_sps_s_files}")

    @classmethod
    @DbUtils.connect
    def create_table_sps_x_files(cls, cursor):
        sql_string = (
            f"CREATE TABLE {cls.table_sps_x_files} ("
            f"id INTEGER PRIMARY KEY, "
            f"file_name VARCHAR(100), "
            f"file_date TIMESTAMP, "
            f"block_name VARCHAR(10));"
        )
        cursor.execute(sql_string)
        print(f"create table {cls.table_sps_x_files}")

    @classmethod
    @DbUtils.connect
    def create_table_sps_r(cls, cursor):
        # create the table according to SPS format
        sql_string = (
            f"CREATE TABLE {cls.table_sps_r} ("
            f"id INTEGER PRIMARY KEY, "
            f"file_id INTEGER REFERENCES {cls.table_sps_r_files}(id) ON DELETE CASCADE, "
            f"sps_type VARCHAR(1), "
            f"line REAL, "
            f"point REAL, "
            f"point_index INTEGER, "
            f"source_type VARCHAR(5),"
            f"easting DOUBLE PRECISION, "
            f"northing DOUBLE PRECISION, "
            f"elevation REAL, "
            f"time_break VARCHAR(9));"
        )
        cursor.executescript(sql_string)

        # once table is created you can add the geomety column
        sql_string = (
            f'SELECT AddGeometryColumn("{cls.table_sps_r}", '
            f'"geom", {EPSG_PROJECT}, "POINT", "XY");'
        )
        cursor.execute(sql_string)
        print(f"create table {cls.table_sps_r}")

    @classmethod
    @DbUtils.connect
    def create_table_sps_s(cls, cursor):
        # create the table according to SPS format
        sql_string = (
            f"CREATE TABLE {cls.table_sps_s} ("
            f"id INTEGER PRIMARY KEY, "
            f"file_id INTEGER REFERENCES {cls.table_sps_s_files}(id) ON DELETE CASCADE, "
            f"sps_type VARCHAR(1), "
            f"line REAL, "
            f"point REAL, "
            f"point_index INTEGER, "
            f"source_type VARCHAR(5),"
            f"easting DOUBLE PRECISION, "
            f"northing DOUBLE PRECISION, "
            f"elevation REAL, "
            f"time_break VARCHAR(9)); "
        )
        cursor.executescript(sql_string)

        # once table is created you can add the geomety column
        sql_string = (
            f'SELECT AddGeometryColumn("{cls.table_sps_s}", '
            f'"geom", {EPSG_PROJECT}, "POINT", "XY");'
        )
        cursor.execute(sql_string)
        print(f"create table {cls.table_sps_s}")

    @classmethod
    @DbUtils.connect
    def create_table_sps_x(cls, cursor):
        # create the table according to SPS format
        sql_string = (
            f"CREATE TABLE {cls.table_sps_x} ("
            f"id INTEGER PRIMARY KEY, "
            f"file_id INTEGER REFERENCES {cls.table_sps_x_files}(id) ON DELETE CASCADE, "
            f"sps_type VARCHAR(1), "
            f"ffid INTEGER, "
            f"src_line REAL, "
            f"src_point REAL, "
            f"src_index INTEGER, "
            f"chan_start INTEGER,"
            f"chan_end INTEGER, "
            f"chan_incr INTEGER, "
            f"rcv_line REAL, "
            f"rcv_point_start REAL, "
            f"rcv_point_end REAL, "
            f"rcv_index INTEGER, "
            f"tb TEXT);"
        )
        cursor.executescript(sql_string)
        print(f"create table {cls.table_sps_x}")

    @classmethod
    @DbUtils.connect
    def update_sps_r_file(cls, sps_file_r: dict, cursor):
        """method to to check if file_name exists in the database, if it does not then
        add the filename to the data base
        returns:
        -1, if file is found
        n, new file_id number if no file is found
        """
        # check if file exists
        sql_string = (
            f"SELECT id FROM {cls.table_sps_r_files} WHERE "
            f"file_name like '%{sps_file_r["file_name"]}' ;"
        )
        cursor.execute(sql_string)
        try:
            # check if id exists
            _ = cursor.fetchone()[0]
            return -1

        except TypeError:
            # no id was found so go on to create one
            pass

        sql_string = (
            f"INSERT INTO {cls.table_sps_r_files} ("
            f"file_name, file_date, block_name) "
            f"VALUES (?, ?, ?); "
        )
        cursor.execute(
            sql_string,
            (
                sps_file_r["file_name"],
                sps_file_r["file_date"],
                sps_file_r["block_name"],
            ),
        )
        return cursor.lastrowid

    @classmethod
    @DbUtils.connect
    def update_sps_r(cls, file_id: int, sps_r_df: pd.DataFrame, cursor):
        progress_message = seis_utils.progress_message_generator(
            f"populate database for table: {cls.table_sps_r}                   "
        )

        sql_sps_record = (
            f"INSERT INTO {cls.table_sps_r} ("
            f"file_id, sps_type, line, point, point_index, source_type, "
            f"easting, northing, elevation, time_break, geom) "
            f'VALUES ({", ".join(["?"]*10)}, MakePoint(?, ?, ?));'
        )

        for _, sps_record in sps_r_df.iterrows():
            point = Point(sps_record.easting, sps_record.northing)

            cursor.execute(
                sql_sps_record,
                (
                    file_id,
                    sps_record.type,
                    sps_record.line,
                    sps_record.point,
                    sps_record.p_index,
                    sps_record.p_code,
                    sps_record.easting,
                    sps_record.northing,
                    sps_record.elevation,
                    sps_record.time_break,
                    point.x,
                    point.y,
                    EPSG_PROJECT,
                ),
            )
            next(progress_message)
        print()

    @classmethod
    @DbUtils.connect
    def update_sps_s_file(cls, sps_file_s, cursor):
        """method to to check if file_name exists in the database, if it does not then
        add the filename to the data base
        returns:
        -1, if file is found
        n, new file_id number if no file is found
        """
        # check if file exists
        sql_string = (
            f"SELECT id FROM {cls.table_sps_s_files} WHERE "
            f"file_name like '%{sps_file_s["file_name"]}' ;"
        )
        cursor.execute(sql_string)
        try:
            # check if id exists
            _ = cursor.fetchone()[0]
            return -1

        except TypeError:
            # no id was found so go on to create one
            pass

        sql_string = (
            f"INSERT INTO {cls.table_sps_s_files} ("
            f"file_name, file_date, block_name) "
            f"VALUES (?, ?, ?); "
        )
        cursor.execute(
            sql_string,
            (
                sps_file_s["file_name"],
                sps_file_s["file_date"],
                sps_file_s["block_name"],
            ),
        )
        return cursor.lastrowid

    @classmethod
    @DbUtils.connect
    def update_sps_s(cls, file_id: int, sps_s_df: pd.DataFrame, cursor):
        progress_message = seis_utils.progress_message_generator(
            f"populate database for table: {cls.table_sps_s}                   "
        )

        sql_sps_record = (
            f"INSERT INTO {cls.table_sps_s} ("
            f"file_id, sps_type, line, point, point_index, source_type, "
            f"easting, northing, elevation, time_break, geom) "
            f'VALUES ({", ".join(["?"]*10)}, MakePoint(?, ?, ?));'
        )

        for _, sps_record in sps_s_df.iterrows():
            point = Point(sps_record.easting, sps_record.northing)

            cursor.execute(
                sql_sps_record,
                (
                    file_id,
                    sps_record.type,
                    sps_record.line,
                    sps_record.point,
                    sps_record.p_index,
                    sps_record.p_code,
                    sps_record.easting,
                    sps_record.northing,
                    sps_record.elevation,
                    sps_record.time_break,
                    point.x,
                    point.y,
                    EPSG_PROJECT,
                ),
            )
            next(progress_message)
        print()

    @classmethod
    @DbUtils.connect
    def update_sps_x_file(cls, sps_file_x, cursor):
        """method to to check if file_name exists in the database, if it does not then
        add the filename to the data base
        returns:
        -1, if file is found
        n, new file_id number if no file is found
        """
        # check if file exists
        sql_string = (
            f"SELECT id FROM {cls.table_sps_x_files} WHERE "
            f"file_name like '%{sps_file_x["file_name"]}' ;"
        )
        cursor.execute(sql_string)
        try:
            # check if id exists
            _ = cursor.fetchone()[0]
            return -1

        except TypeError:
            # no id was found so go on to create one
            pass

        sql_string = (
            f"INSERT INTO {cls.table_sps_x_files} ("
            f"file_name, file_date, block_name) "
            f"VALUES (?, ?, ?); "
        )
        cursor.execute(
            sql_string,
            (
                sps_file_x["file_name"],
                sps_file_x["file_date"],
                sps_file_x["block_name"],
            ),
        )
        return cursor.lastrowid

    @classmethod
    @DbUtils.connect
    def update_sps_x(cls, file_id: int, sps_x_df: pd.DataFrame, cursor):
        progress_message = seis_utils.progress_message_generator(
            f"populate database for table: {cls.table_sps_x}                   "
        )

        sql_sps_record = (
            f"INSERT INTO {cls.table_sps_x} ("
            f"file_id, sps_type, ffid, src_line, src_point, src_index, chan_start, "
            f"chan_end, chan_incr, rcv_line, rcv_point_start, rcv_point_end, "
            f"rcv_index, tb) "
            f'VALUES ({", ".join(["?"]*14)});'
        )

        for _, sps_record in sps_x_df.iterrows():

            cursor.execute(
                sql_sps_record,
                (
                    file_id,
                    sps_record.type,
                    sps_record.ffid,
                    sps_record.src_line,
                    sps_record.src_point,
                    sps_record.src_index,
                    sps_record.chan_start,
                    sps_record.chan_end,
                    sps_record.chan_incr,
                    sps_record.rcv_line,
                    sps_record.rcv_point_start,
                    sps_record.rcv_point_end,
                    sps_record.rcv_index,
                    sps_record.tb,
                ),
            )
            next(progress_message)
        print()

    @classmethod
    def get_sps_data_by_time(cls, start_time, end_time):
        """retrieve vp data by time interval
        arguments:
          start_time: datetime object
          end_time: datetime object
        returns:
          pandas dataframe with all database attributes
        """
        assert end_time >= start_time, "end time must be greater equal than start time"

        engine = DbUtils().get_db_engine()
        sql_string = (
            f"SELECT * FROM {cls.table_sps} WHERE "
            f"time_break BETWEEN '{start_time}' AND '{end_time}' "
            f"ORDER BY time_break;"
        )
        return pd.read_sql_query(sql_string, con=engine)

    @classmethod
    def get_sps_data_by_date(cls, production_date):
        """retrieve vp data by date
        arguments:
          database_table: 'VAPS' or 'VP'
          production_date: datetime object
        returns:
          pandas dataframe with vp attributes for production_date
        """
        engine = DbUtils().get_db_engine()
        sql_string = (
            f"SELECT * FROM {cls.table_sps} WHERE "
            f'DATE(time_break) = \'{production_date.strftime("%Y-%m-%d")}\';'
        )
        return pd.read_sql_query(sql_string, con=engine)

    @classmethod
    def get_vp_data_by_line(cls, line):
        """retrieve vp data by line number
        arguments:
          line: integer
        returns:
          pandas dataframe with all database attributes
        """
        engine = DbUtils().get_db_engine()
        sql_string = (
            f"SELECT * FROM {cls.table_sps} WHERE " f"line = {line} ORDER BY station;"
        )
        return pd.read_sql_query(sql_string, con=engine)

    @classmethod
    @DbUtils.connect
    def get_all_line_points(cls, block_name, cursor):
        """get all line, point of the table_sps in a pandas df"""
        sql_string = (
            f"SELECT line, point, easting, northing, elevation FROM {cls.table_sps} as r "
            f"INNER JOIN {cls.table_sps_files} as f ON f.id = r.file_id "
            f'WHERE f.block_name = "{block_name}";'
        )
        engine = DbUtils().get_db_engine()
        sps_df = pd.read_sql_query(sql_string, con=engine)

        return sps_df
