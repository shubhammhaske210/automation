import gslide_cg.gdrive_utils as gu
import time
from wbr_utils.wbr_automation_class_config import DeckStatusTracker
from Python.wbr_utils import wbr_automation_utils as wau

sheet_id = '1szFvsCchOhQUs7Z2ROK5558_PPOkDthUZFlMl7Ik6Wg'
sheet_name = 'WBR Output Tracker v2'
col = 'a'
SLIDES_IN_SCOPE = None
if __name__ == '__main__':
    drive_conn, slide_conn, sheet_conn = gu.connect_to_all_google_apis()
    gu.find_first_empty_cell_in_sheet_column(sheet_conn, sheet_id,sheet_name,col)