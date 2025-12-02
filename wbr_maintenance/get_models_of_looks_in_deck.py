import looker_sdk
import Python.automation_util.gdrive_utils as gu
from Python.WBR_Automation.wbr_utils.wbr_automation_class_config import DeckStatusTracker, SlideStatusTracker
import os

def add_model_look_num_to_dict(model_dict, model, look):
    if model in model_dict:
        # Append to the existing list if the key already exists
        model_dict[model].append(look)
    else:
        # Create a new list for new keys
        model_dict[model] = [look]


SDK_CRED = 'looker.ini'
if __name__ == '__main__':
    os.environ['looker_creds'] = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'credentials', SDK_CRED)

    template_id = '1uvntx0g7_wO2TEh5P0gBYqLppQaVDrXaorEsm1NSOh8'  # companywide
    # template_id = '12Hv-orI5260uPtAFfIr7F9HiUcnMzMrUeCo-Q2yxonw'  # testing template
    prs_id = template_id

    deck_obj = DeckStatusTracker(prs_id,
                                 drive_conn=gu.get_drive_connection(),
                                 slide_conn=gu.get_slide_connection(),
                                 sheet_conn=gu.get_sheet_connection(),
                                 looker_sdk=looker_sdk.init40(os.environ.get('looker_creds')),
                                 cur=None,
                                 create_copy=False)

    model_dict = {}
    view_dict = {}

    # Loop through each slide in the presentation
    for i, slide_dict in enumerate(reversed(deck_obj.presentation['slides'])):
        # print(f"Slide {i + 1}: {slide_dict['objectId']}")
        slide_status = SlideStatusTracker()
        slide_status.add_slide_number(i + 1)
        slide_status.fill_slide_details(slide_dict, prs_id)
        slide_status.add_slide_conn(slide_conn)
        slide_status.add_drive_conn(drive_conn)
        slide_status.add_sheet_conn(sheet_conn)

        if slide_status.is_hidden:
            continue

        if slide_status.speaker_notes is None or len(slide_status.slide_update_notes_list) == 0:
            continue

        for update_note in slide_status.slide_update_notes_list:
            try:
                update_dict = gu.get_update_map_from_notes(update_note)
            except:
                continue
            try:
                if update_dict[0].get('look_id') is not None:
                    look_id = str(update_dict['look_id'])
                    # look_id = '5734'
                    print(look_id)
                    look = deck_obj.sdk.look(look_id=look_id)
                    model = look['query']['model']
                    view = look['query']['view']
                    add_model_look_num_to_dict(model_dict, model, look_id)
                    add_model_look_num_to_dict(view_dict, view, look_id)
            except:
                pass
                # try:
                #     explore = sdk.lookml_model_explore(lookml_model_name=model, explore_name=view)
                #     print(f'   {explore.sql_table_name}')
                #     # print(f'{look_id} - # of joins {len(explore.joins)}')
                #     for join in explore.joins:
                #         print(f'      {look_id} - {join.sql_table_name}')
                #         # join_table_name = join['name']
                #         x=1
                #     #     if join.sql_table_name and 'LOOKER_PDT' in join.sql_table_name:
                #     #         print(f"PDT Name: {join.sql_table_name}")
                #     #         print(f"View Name: {join.name}")
                #     #         print(f"Relationship: {join.relationship}")
                #     #         print(f"SQL Table Name: {join.sql_table_name}")
                #     #         x=1
                # except:
                #     x=1
                #     pass
                # x=1
    print(model_dict)
    print(view_dict)
    x = 1
