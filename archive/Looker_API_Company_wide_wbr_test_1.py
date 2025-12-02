import os

import looker_sdk

import wbr_utils.gdrive_utils as gu
import time
from _datetime import datetime
from wbr_utils.wbr_automation_class_config import DeckStatusTracker
from Python.wbr_utils import wbr_automation_utils as wau

INI_PATH = r'/'

if __name__ == '__main__':
    #todo this whole thing needs a wrapper that it can fail and still leave slide comments
    os.environ['image_save_location'] = '1CSWpQYcAWLX8mF0CWikkt0cxl7r9LmmV'
    os.environ['template_location'] = ''
    os.environ['output_location'] = '1C1J4gbxC1_hz04y2kMDheP2qrE2lmZho'  # WBR Output (mydrive)
    drive_conn, slide_conn, sheet_conn = gu.connect_to_all_google_apis()
    sdk = looker_sdk.init40(os.path.join(os.path.dirname(__file__), '../credentials', "looker.ini"))

    CREATE_COPY = True

    #todo when it copies it should inherit permissions


    # template_id = '12Hv-orI5260uPtAFfIr7F9HiUcnMzMrUeCo-Q2yxonw'  # testing template

    # template_id = '1dLkJnGTdIIs__9kHIkTykqEjvWQrxvNJnNdXhhA5_lQ'  # companywide
    # template_id = '1NhrPfhgH2LvHFy4MJ3us9yDsTbVvFlJ0BQ_jubkS_gM'  # Insurance
    # template_id = '1jVeqehJdJ7CfwympTAAZCmFxILJVwPKxPGFZ7rDfwP4'  # Patient Experience - Search and Bookings
    template_id = '1YMxd6nb4F_9Ns0pJRtoaVRjb0rJC8NFWCHjuopNaYCE'  # Patient Experience - Engagement
    template = slide_conn.presentations().get(presentationId=template_id).execute()
    if CREATE_COPY:
        # todo create folder based on the week
        prs_obj = gu.copy_file_in_drive(drive_connection=drive_conn,
                                        file_id=template_id,
                                        # new_location_id=os.environ.get('output_location'),
                                        new_file_name=f"{template['title']} - {str(datetime.today()).split(' ')[0]}"
                                        )
        prs_id = prs_obj['id']
    else:
        prs_id = template_id
    print(f'https://docs.google.com/presentation/d/{prs_id}')
    presentation = slide_conn.presentations().get(presentationId=prs_id).execute()

    t0 = time.time()
    deck_status = DeckStatusTracker()
    deck_status.add_prs_id(prs_id)

    # Loop through each slide in the presentation
    for i, slide_dict in enumerate(presentation['slides']):
        # Updates the slide object with relevant information
        slide_status = wau.initialize_slide_obj(slide_dict, prs_id, slide_conn, drive_conn, sheet_conn)
        slide_status.add_slide_number(i + 1)

        if slide_status.is_hidden:
            # hidden slides are skipped
            deck_status.update_deck_stats_from_slide_class(slide_status)
            continue

        if slide_status.speaker_notes is None or len(slide_status.slide_update_notes_list) == 0:
            # slides with no notes, or no observed jinja pattern are skipped
            deck_status.update_deck_stats_from_slide_class(slide_status)
            continue

        print(f'slide{slide_status.slide_number} - Notes dict: {slide_status.slide_update_notes_list}')
        # pattern = r"\{\{([^{}]+)\}\}"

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

    gu.clear_all_existing_temp_images(drive_conn, os.environ.get('image_save_location'))
    print(deck_status.deck_url)
