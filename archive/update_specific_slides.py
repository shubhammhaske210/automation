import looker_sdk
import os
import wbr_utils.gdrive_utils as gu
import time
from wbr_utils.wbr_automation_class_config import DeckStatusTracker
from Python.wbr_utils import wbr_automation_utils as wau

INI_PATH = r'/'

PRS_ID = '12Hv-orI5260uPtAFfIr7F9HiUcnMzMrUeCo-Q2yxonw' #testing template

# PRS_ID = '1bLGa8H7Z4HcARAS9f0uU0kWV_cWP2XgXsm5FJr5Ppa8'
SLIDES_IN_SCOPE = [1]
if __name__ == '__main__':
    drive_conn, slide_conn, sheet_conn = gu.connect_to_all_google_apis()
    sdk = looker_sdk.init40(os.path.join(os.path.dirname(__file__), '../credentials', "looker.ini"))

    deck_obj = DeckStatusTracker(PRS_ID,
                                 drive_conn=drive_conn,
                                 slide_conn=slide_conn,
                                 sheet_conn=sheet_conn,
                                 looker_sdk=sdk,
                                 create_copy=False)

    # Loop through each slide in the presentation
    for slide_num in SLIDES_IN_SCOPE:
        slide_dict = deck_obj.presentation['slides'][slide_num - 1] #Not sure why i need to do sub 1
        slide_status = wau.initialize_slide_obj(slide_dict, prs_id, slide_conn, drive_conn, sheet_conn)
        slide_status.add_slide_number(slide_num)

        if slide_status.speaker_notes is None or len(slide_status.slide_update_notes_list) == 0:
            deck_status.update_deck_stats_from_slide_class(slide_status)
            continue

        print(f'slide{slide_status.slide_number} - Notes dict: {slide_status.slide_update_notes_list}')
        # pattern = r"\{\{([^{}]+)\}\}"

        # for note_key, note_values in slide_status.slide_update_keys.items():
        for update_note in slide_status.slide_update_notes_list:
            # todo update key time
            update_dict = gu.get_update_map_from_notes(update_note)
            missing_update_keys = slide_status.validate_update_map_input_keys(update_dict)
            # If there are missing keys, update the fail note and move to the next update
            if len(missing_update_keys) > 0:
                wau.add_update_status_to_slide_note_class(slide_status,
                                                          note_key_=update_note,
                                                          status=False,
                                                          note=missing_update_keys,
                                                          timestamp=time.time() - slide_status.slide_start_time)
                continue

            slide_status.add_slide_update_instructions(update_dict)

            # We follow our update pathways here
            wau.run_update_pathway_from_update_dict(sdk, slide_status, update_dict)

            # todo - To discuss, should we refresh the elements on the slide here?
        wau.add_update_note_to_slide(slide_status)
        deck_status.update_deck_stats_from_slide_class(slide_status)
    wau.add_summary_stat_slide(deck_status)

    # delete all files in image save location
    # try:
    #     [gu.delete_file_from_drive(drive_conn, a['id']) for a in
    #      gu.get_id_of_all_files_in_gdrive_location(drive_conn, os.environ.get('image_save_location'))]
    # except:
    #     pass

    print(deck_status.deck_url)
