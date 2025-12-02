import os

slides_in_scope = None
wbr_pune_hook = 'TAY84HH6D/B07QV7ZC5JM/NcbwwXqbuf3d1KV35mGtIFts'
os.environ['alert_channel_hook'] = 'TAY84HH6D/B07QQU0KX7A/nZCDcGsAP4gXwJd9dkrGZlkK'  # wbr_tactical

# deprecated
# patient_s_and_b = {'template_id': '1jVeqehJdJ7CfwympTAAZCmFxILJVwPKxPGFZ7rDfwP4',
#                    'destination_folder_id': '1nuAmkZKnmHTz-EXN25T3PvXmnpIAlSAS',
#                    'create_copy': True,
#                    'update_hidden': False,
#                    'slides_in_scope': slides_in_scope,
#                    'slack_alert': '<@tanvi.malik> & <@simonel.garrad>',
#                    'slack_hook': os.environ.get('alert_channel_hook')
#                    }
#
# deprecated
# # Patient Experience - Engagement
# patient_engagement = {'template_id': '1YMxd6nb4F_9Ns0pJRtoaVRjb0rJC8NFWCHjuopNaYCE',
#                       'destination_folder_id': '',
#                       'create_copy': True,
#                       'update_hidden': False,
#                       'slides_in_scope': slides_in_scope,
#                       'slack_alert': '<@tanvi.malik> & <@simonel.garrad>',
#                       'slack_hook': os.environ.get('alert_channel_hook')
#                       }

# deprecated
# Patient Experience - Appt Experience
# patient_appt_experience = {'template_id': '1I3A-6M_XuiH0wdrgHl8AmN5Qf2_aEGgkzFDixEx7cxM',
#                            'destination_folder_id': '',
#                            'create_copy': True,
#                            'update_hidden': False,
#                            'slides_in_scope': slides_in_scope,
#                            'slack_alert': '<@tanvi.malik> & <@simonel.garrad>',
#                            'slack_hook': os.environ.get('alert_channel_hook')
#
#                            }

# deprecated
# patient_experience_v2 = {'template_id': '1zWN6_AuZ5urJWTVnBd4zvFtcUMdNqdd5lbliPprBJVk',
#                          'destination_folder_id': '',
#                          'create_copy': True,
#                          'update_hidden': False,
#                          'slides_in_scope': slides_in_scope,
#                          'slack_alert': '<@tanvi.malik> & <@simonel.garrad>',
#                          'slack_hook': os.environ.get('alert_channel_hook')
#                          }

new_patient_wbr_v3 = {'template_id': '1UEfA1E92DULjmMkcz07r47W44Sd-DaEc2ezgOclBkTM',
                      'destination_folder_id': '1w9hwS-AQUOEH6OwVQYEbQNKwyk-Oye5z',
                      'create_copy': True,
                      'update_hidden': False,
                      'slides_in_scope': slides_in_scope,
                      'slack_alert': '<@tanvi.malik> & <@U07UAFFPEG3>>', #eshant
                      'slack_hook': os.environ.get('alert_channel_hook')
                      }

# companywide
company_wide = {'template_id': '1dLkJnGTdIIs__9kHIkTykqEjvWQrxvNJnNdXhhA5_lQ',
                'destination_folder_id': '1X6O3t9AEeAFndD9LiQIgTPPHcWbIYPR_',
                'create_copy': True,
                'update_hidden': False,
                'slides_in_scope': slides_in_scope,
                'slack_alert': '<@prithwidip.das> & <@hemant.jaiswal>',
                'slack_hook': os.environ.get('alert_channel_hook')
                }

# Local
local = {'template_id': '1l7luOw4OFp952TnIQzi4_VJxdAoIqNm7Yxjv7R8yM7A',
         'destination_folder_id': '14Xlgf1nuTDSTc3EntRsotrUlb_X0C3lB',
         'create_copy': True,
         'update_hidden': False,
         'slides_in_scope': slides_in_scope,
         'slack_alert': 'Hi <@shubham.mhaske> & <@hemant.jaiswal> ',
         'slack_hook': os.environ.get('alert_channel_hook')
         }

# Enterprise
enterprise = {'template_id': '18hAgTKmhiA1mPJ0IKwGX-cotIhzFRh7x4upEPAozMQY',
              'destination_folder_id': '1bRnmHTpkLauLkXkhdVD55WRYkctee9n6',
              'create_copy': True,
              'update_hidden': False,
              'slides_in_scope': slides_in_scope,
              'slack_alert': '<@shubham.mhaske> & <@hemant.jaiswal>',
              'slack_hook': os.environ.get('alert_channel_hook')
              }

# SEO
seo = {'template_id': '1unwkdl3cUyg9ObThvWDKl7NpgY6uFHjyUz1cchuMVvg',
       'destination_folder_id': '1IfZX50RXEI9ghhEHXzUPRYF0ZhdfS2dr',
       'create_copy': True,
       'update_hidden': False,
       'slides_in_scope': slides_in_scope,
       'slack_alert': '<@tanvi.malik> & <@U07UAFFPEG3>', #eshant
       'slack_hook': os.environ.get('alert_channel_hook')
       }

interop = {'template_id': '1cvcyGJbhmPVVBhMuT6kfPxLm0HbobhkpUZZbLA6aygc',
           'destination_folder_id': '1vAUBSky90sU92PUGsnicAxBEcO07ZNh_',
           'create_copy': True,
           'update_hidden': False,
           'slides_in_scope': slides_in_scope,
           'slack_alert': '<@simonel.garrad> & <@vaishnavi.suggu>',
           'slack_hook': os.environ.get('alert_channel_hook')
           }

spo = {'template_id': '12_OF3KLJGiMu5H4w1iYWEz97VTs4TzAG4Rz4v7v_vsM',
       'destination_folder_id': '1BauL0JATGMmfTIaQmb15zttr4PXOWuvA',
       'create_copy': True,
       'update_hidden': False,
       'slides_in_scope': slides_in_scope,
       'slack_alert': '<@richard.chang>, <@U052G9T5C4X>, <@U07BQTMCVN0>, <@amalia.frohna> - Note this has not gone through PDA QA (cc: <@simonel.garrad> & <@vaishnavi.suggu>)',
       'slack_hook': wbr_pune_hook
       }

operations_qualification = {'template_id': '1JhnS5uyv-rLe0RbI0uBvjTZzVpcJiLfhOqE4u-VhjBE',
                            'destination_folder_id': '1x42SCqSIeWWEkqYXKaF3yKydhf9g7ieM',
                            'create_copy': True,
                            'update_hidden': False,
                            'slides_in_scope': slides_in_scope,
                            'slack_alert': '<@prithwidip.das> & <@hemant.jaiswal>',
                            'slack_hook': os.environ.get('alert_channel_hook')
                            }
appointments = {'template_id': '1fpsmb3ha50NNzygRnaXLKtofrnhoby1W3BpMc9haJFE',
                'destination_folder_id': '1Qj06A5-wufPALFTueb0xeTxuFLJt2Of_',
                'create_copy': True,
                'update_hidden': False,
                'slides_in_scope': slides_in_scope,
                'slack_alert': '<@simonel.garrad>',
                'slack_hook': os.environ.get('alert_channel_hook')
                }

strategic_finance = {'template_id': '1LOqr13q8zcvL8Xdik0B7zNvaNB4d7Yqwt99ZKfrJ83c',
                     'destination_folder_id': '17aVl5NtV7Np8_9qPA_ud6rMIKC5nGlhT',
                     'create_copy': True,
                     'update_hidden': True,
                     'slides_in_scope': slides_in_scope,
                     'slack_alert': '<@simonel.garrad> & <@vaishnavi.suggu>',
                     'slack_hook': os.environ.get('alert_channel_hook')
                     }

provider_product = {'template_id': '1B_PP70B87-gRvB3rezShZ37-CIpvhToRyIEpsNAtpgQ',
                    'destination_folder_id': '1jPfw5Txiwv1TltEwBsQVuw8OQwpYzkVw',
                    'create_copy': True,
                    'update_hidden': False,
                    'slides_in_scope': slides_in_scope,
                    'slack_alert': '<@vaishnavi.suggu>',
                    'slack_hook': os.environ.get('alert_channel_hook')
                    }

# deprecated
# seo_monthly = {'template_id': '1ga9tZs6RyjNy6k8UNa_uNOPuYbwRs-PdskCMlaiWDJo',
#                'destination_folder_id': '14_xoCuGR-IQmYU1TEE2vqZCSV7Wnq1Ir',
#                'create_copy': True,
#                'update_hidden': False,
#                'slides_in_scope': None,
#                'slack_alert': '<@tristan.prinz>',
#                'slack_hook': wbr_pune_hook
#                }

local_sales_huddle = {'template_id': '118tmjlov3J0IUrrN9cKUYdut4Mn3M-SmHb_QrDh7P5Y',
                      'destination_folder_id': '1BrNM0ohKjgUEgA3_76zVo3eTdIPmYLW1',
                      'create_copy': True,
                      'update_hidden': False,
                      'slides_in_scope': None,
                      'slack_alert': '<@shubham.mhaske>',
                      'slack_hook': os.environ.get('alert_channel_hook')
                      }

scheduling = {'template_id': '1p1jS7CE8FYCQngARlTI2Yu4-ugR7kAyFx3G59MGPITI',
              'destination_folder_id': '1GzqmYUNnajXMt1mkx5vorzKz2k8rb9H_',
              'create_copy': True,
              'update_hidden': False,
              'slides_in_scope': None,
              'slack_alert': '<@U07TW4BR8KZ> & <@U07UAFFPEG3>',
              'slack_hook': os.environ.get('alert_channel_hook')
              }

service = {'template_id': '1houohHV59s5MU7TxPxlkA3ZzFrROB5oSRGW4SeDuuD4',
           'destination_folder_id': '18kSuS3-5dBwLAVu4f1Jk_p3eMCsiMU6W',
           'create_copy': True,
           'update_hidden': False,
           'slides_in_scope': None,
           'slack_alert': '<@U07TW4BR8KZ> & <@U07UAFFPEG3>',
           'slack_hook': os.environ.get('alert_channel_hook')
           }

zo = {'template_id': '1aWZIRhtoESf_FI0a6k-DemTHKha5evrnD0nhtyECqTE',
           'destination_folder_id': '1fyRhJsmObC8GNOX2-XbuJAMLHtAhBgYL',
           'create_copy': True,
           'update_hidden': False,
           'slides_in_scope': None,
           'slack_alert': '<@U08B9KQ069G> - Note this has not gone through PDA QA (cc: <@vaishnavi.suggu>)',
           'slack_hook': wbr_pune_hook
    }

# deprecated
# payor = {'template_id': '1gzFnZqMv3XS1LNU7ZG2Bfc0taKPu5gyIPBDTrWOyWSc',
#            'destination_folder_id': '1zKhUbbea77lBVZB3O5v9N8NcOxvL2RSG',
#            'create_copy': True,
#            'update_hidden': False,
#            'slides_in_scope': slides_in_scope,
#            'slack_alert': '<@simonel.garrad> & <@vaishnavi.suggu>',
#            'slack_hook': os.environ.get('alert_channel_hook')
#          }

payor_wellhive = {'template_id': '1KbXh1dqy7NTLeO-Y036LsrtDpxY0xSkgNubrKEl765o',
           'destination_folder_id': '1zKhUbbea77lBVZB3O5v9N8NcOxvL2RSG',
           'create_copy': True,
           'update_hidden': False,
           'slides_in_scope': slides_in_scope,
           'slack_alert': '<@simonel.garrad> & <@vaishnavi.suggu>',
           'slack_hook': os.environ.get('alert_channel_hook')
         }

payor_bsc = {'template_id': '1lOM4nskZeBabYnR-I0HMglj7fmFsSqwl-k2FrnCsTHM',
           'destination_folder_id': '1zKhUbbea77lBVZB3O5v9N8NcOxvL2RSG',
           'create_copy': True,
           'update_hidden': False,
           'slides_in_scope': slides_in_scope,
           'slack_alert': '<@simonel.garrad> & <@vaishnavi.suggu>',
           'slack_hook': os.environ.get('alert_channel_hook')
         }

trust_safety = {'template_id': '1Abxj6arJ5cQOPKJAxzgMS-A_bmG86aEiyKPUgDkU9Dc',
           'destination_folder_id': '1INwReUAZLwWt49pFDgbkgQxLPelxFzJV',
           'create_copy': True,
           'update_hidden': False,
           'slides_in_scope': slides_in_scope,
           'slack_alert': '<@prithwidip.das> & <@hemant.jaiswal>',
           'slack_hook': os.environ.get('alert_channel_hook')
         }

optum = {'template_id': '1NJ22MGF_4s1rjbx9BwbzMfvDvJmuVD1w5NzjDr8Ao2s',
           'destination_folder_id': '15cLDpe1ReTEuzz_HQcPzWlwv0sO0rYGH',
           'create_copy': True,
           'update_hidden': False,
           'slides_in_scope': slides_in_scope,
           # 'slack_alert': '<@prithwidip.das> & <@hemant.jaiswal>',
           # 'slack_hook': os.environ.get('alert_channel_hook')
         }
