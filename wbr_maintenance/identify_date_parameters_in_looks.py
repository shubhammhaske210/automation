import looker_sdk
import os
from Python.automation_util import cistern_conn
import pandas as pd
import json
from Python.automation_util.gdrive_utils import get_gspread_conn, gsheet_df_update

# 1. pull looks/WBR/slide id from latest WBRs
# 2. Check look data
# 3. extract explorer name
# 4. check if date param exists in filters
# 5. save list

# Note that this query is not that dynamic and should be reviewed closer to go-live
QUERY = '''select TEMPLATE_NAME
     , SLIDE_NUMBER
     , SLIDE_ID
     , LOOK_ID
     , LOOKER_LOOK_TITLE
     , LOOKER_MODEL
     , LOOKER_VIEW
     , null as has_filter_in_place
     , null as all_filters
     , getdate() as data_pulled_on
from CISTERN_EXPERIMENTAL.EXPERIMENTAL.WBR_AUDIT_LOG_VW
-- where automation_id in
    where TEMPLATE_NAME not ilike '%testing%'
      and TEMPLATE_NAME not ilike '%2025%'
      and update_type = 'look'
        and look_id is not null

    and REPORT_START_TIME_UTC >= dateadd('week',-1, getdate())
-- group by all
qualify rank() over (partition by TEMPLATE_NAME order by REPORT_START_TIME_UTC) =1
order by 1,2

'''


# Function to update a Google Sheet with DataFrame content
def add_to_gsheet(df):
    """
    Updates the 'Audit' worksheet in the Google Sheet with the provided DataFrame.
    """
    gc = get_gspread_conn()  # Google Sheets API connection

    # Saving to LoE file: https://docs.google.com/spreadsheets/d/1NuAadisbsD-999k8MpMGhLILxdUA__jljrIT7ZpKSCk/edit?gid=1823802397#gid=1823802397
    file_id = '1NuAadisbsD-999k8MpMGhLILxdUA__jljrIT7ZpKSCk'  # Google Sheet ID
    sh = gc.open_by_key(file_id)
    worksheet = sh.worksheet('Audit 3.11.25')

    # Update the worksheet with DataFrame content
    gsheet_df_update(worksheet, df, 'A2')


# Main function
if __name__ == '__main__':
    # Set Looker SDK credentials
    SDK_CRED = 'looker.ini'
    os.environ['looker_creds'] = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'credentials', SDK_CRED)

    # Initialize Looker SDK and Snowflake connection
    sdk = looker_sdk.init40(os.environ.get('looker_creds'))
    cur = cistern_conn.snowflake_conn()

    # Execute the SQL query and load results into a DataFrame
    df = pd.DataFrame(cur.sql(QUERY).collect())

    # Process each row to update HAS_FILTER_IN_PLACE and ALL_FILTERS
    for idx, row in df.iterrows():
        look_id = row["LOOK_ID"]
        look_obj = sdk.look(look_id=look_id)
        filters = look_obj.query.filters

        # Update the DataFrame with filter details
        try:
            df.at[idx, "HAS_FILTER_IN_PLACE"] = 'time_period_crossview.date_interval_selector' in filters
        except:
            pass
        try:
            df.at[idx, "ALL_FILTERS"] = json.dumps(filters)
        except:
            pass

    # Add the updated DataFrame to Google Sheets
    add_to_gsheet(df)
