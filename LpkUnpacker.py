import os
import sys
import stat
import subprocess
import codecs
import json
import cv2
from urllib.parse import urlparse, parse_qs
from Core.lpk_loader import *
from Core.utils import *
from PIL import Image
import argparse
import win32api
import win32con
import pythoncom
import win32com.client
# sys.setrecursionlimit(256000000)

# Variables
vtuberstudio_appid = 616720
modelname_ = "Model_"
steamapps_path = "F:\\Steam\\steamapps"
steamcmd_location_path = "D:\\steamCMD"
steamcmd_path = f"{steamcmd_location_path}\\steamcmd.exe"
origin_model_path = f"{steamcmd_location_path}\\steamapps\\workshop\\content\\{vtuberstudio_appid}\\"
vtuberstudio_models_path = f"{steamapps_path}\\common\\VTube Studio\\VTube Studio_Data\\StreamingAssets\\Live2DModels\\"

# Let's code!
print("Get started")

# Setting up tour setup!
print("Setting up")
parser = argparse.ArgumentParser()
parser.add_argument("steam_workshop_link", help="link for steam workshop")
args = parser.parse_args()
link = args.steam_workshop_link
parsed_url = urlparse(link)
query_params = parse_qs(parsed_url.query)
file_id = query_params.get('id')[0]
id = file_id
version = 0
lpkfile = f"{id}.lpk"
folder_path = f'{origin_model_path}{id}\\'
print(f'Setting up link: {link}')
print(f'Setting up parsed_url: {parsed_url}')
print(f'Setting up query_params: {query_params}')
print(f'Setting up file_id: {file_id}')
print(f'Setting up id: {id}')
print(f'Setting up version: {version}')
print(f'Setting up lpkfile: {lpkfile}')
print(f'Setting up folder_path: {folder_path}')

# Status
duplicate_err = False
while True:
    if os.path.exists(f'{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.model3.json') or \
            os.path.exists(f'{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.model1.json'):
        print(f'We found a duplicate version of the Live2D Model: {version}')
        version += 1
    else:
        break
# Convert PNG to ICO
def convert_to_ico(png_path, ico_path):
    image = Image.open(png_path)
    image.save(ico_path, format='ICO')

def unset_read_only(folder_path):
    attributes = win32api.GetFileAttributes(folder_path)
    attributes &= ~win32con.FILE_ATTRIBUTE_READONLY
    win32api.SetFileAttributes(folder_path, attributes)
def change_folder_icon(changeto_folder_path, changeto_ico_path):
    desktop_ini_path = os.path.join(changeto_folder_path, 'desktop.ini')
    
    # Create or modify the desktop.ini file
    with open(desktop_ini_path, 'w') as ini_file:
        ini_file.write('[.ShellClassInfo]\n')
        ini_file.write(f'IconResource={changeto_ico_path},0\n')
    
    # Set the folder attributes to system and hidden
    folder_attributes = (os.stat(changeto_folder_path).st_file_attributes | 0x100 + 0x2)
    os.chmod(changeto_folder_path, folder_attributes)
    
    # Refresh the folder to apply the changes
    parent_path = os.path.abspath(os.path.join(changeto_folder_path, os.pardir))
    os.system(f'attrib +s +h "{parent_path}"')
    subprocess.run(f'cmd /c "cd /d "{changeto_folder_path}" && ren icon.ico desktop.ini && attrib +r +s +h desktop.ini && attrib +r +h "{changeto_folder_path}""', shell=True)
    unset_read_only(changeto_folder_path)

if duplicate_err==False:
    # Download
    if not os.path.exists(f"{origin_model_path}{id}\\config.json"):
        print("Downloading...")
        command = f'{steamcmd_path} +login anonymous +workshop_download_item 616720 {id} +quit'

        # Run SteamCMD command
        subprocess.call(command, shell=True)

    # Process
    print("Processing...")
    subprocess.run(f'mkdir "{origin_model_path}{id}\\Output"', shell=True)
    subprocess.run(f'mkdir "{vtuberstudio_models_path}\\{modelname_}{version}"', shell=True)
    lpk_files = [file for file in os.listdir(folder_path) if file.endswith('.lpk')]
    for lpk_file in lpk_files:
        lpkfile = lpk_file
    loader = LpkLoader(f"{origin_model_path}{id}\\{lpkfile}", f"{origin_model_path}{id}\\config.json")
    loader.extract(f"{origin_model_path}{id}\\Output")
    # Specify the paths
    png_path = f'{origin_model_path}{id}\\Output\\character\\icon.png'
    ico_path = f'{origin_model_path}{id}\\Output\\character\\icon.ico'
    ico_folder_path = f'{vtuberstudio_models_path}{modelname_}{version}'
    subprocess.run(f'for %I in ("{origin_model_path}{id}\\*.png") do copy "%I" "{origin_model_path}{id}\\Output\\character\\icon.png"', shell=True)
    # Convert PNG to ICO
    convert_to_ico(png_path, ico_path)
    try:
        if not os.path.exists(f'{origin_model_path}{id}\\Output\\character\\FileReferences_Textures_0_0.png'):
            print('This is not a Live2D version 3')
            sys.exit()
        subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\model0.json" rename "{origin_model_path}{id}\\Output\\character\\model0.json" "{modelname_}{version}.model3.json"', shell=True)
        im = cv2.imread(f'{origin_model_path}{id}\\Output\\character\\FileReferences_Textures_0_0.png')
        h, w, c = im.shape
    except:
        try:
            if not os.path.exists(f'{origin_model_path}{id}\\Output\\character\\textures_0_0.png'):
                print('This is not a Live2D version 1')
                sys.exit()
            subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\model0.json" rename "{origin_model_path}{id}\\Output\\character\\model0.json" "{modelname_}{version}.model1.json"', shell=True)
            im = cv2.imread(f'{origin_model_path}{id}\\Output\\character\\textures_0_0.png')
            h, w, c = im.shape
        except:
            if not os.path.exists(f'{origin_model_path}{id}\\Output\\character\\textures_$values_0_0.png'):
                print('This is not a Live2D version $values')
                print('Please make sure this is a Live2D model for VTube Studio version 3 or 1.')
                sys.exit()
            subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\model0.json" rename "{origin_model_path}{id}\\Output\\character\\model0.json" "{modelname_}{version}.model1.json"', shell=True)
            im = cv2.imread(f'{origin_model_path}{id}\\Output\\character\\textures_$values_0_0.png')
            h, w, c = im.shape
    subprocess.run(f'mkdir "{origin_model_path}{id}\\Output\\character\\{modelname_}{version}.{w}"', shell=True)
    subprocess.run(f'mkdir "{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.{w}"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\model_0.moc3" rename "{origin_model_path}{id}\\Output\\character\\model_0.moc3" "{modelname_}{version}.moc3"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\FileReferences_Moc_0.moc3" rename "{origin_model_path}{id}\\Output\\character\\FileReferences_Moc_0.moc3" "{modelname_}{version}.moc3"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\FileReferences_Textures_0_0.png" rename "{origin_model_path}{id}\\Output\\character\\FileReferences_Textures_0_0.png" "{modelname_}{version}_0.png"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\FileReferences_Textures_1_0.png" rename "{origin_model_path}{id}\\Output\\character\\FileReferences_Textures_1_0.png" "{modelname_}{version}_1.png"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\FileReferences_Textures_2_0.png" rename "{origin_model_path}{id}\\Output\\character\\FileReferences_Textures_2_0.png" "{modelname_}{version}_2.png"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\FileReferences_Textures_3_0.png" rename "{origin_model_path}{id}\\Output\\character\\FileReferences_Textures_3_0.png" "{modelname_}{version}_3.png"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\FileReferences_Textures_4_0.png" rename "{origin_model_path}{id}\\Output\\character\\FileReferences_Textures_4_0.png" "{modelname_}{version}_4.png"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\FileReferences_Textures_5_0.png" rename "{origin_model_path}{id}\\Output\\character\\FileReferences_Textures_5_0.png" "{modelname_}{version}_5.png"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\FileReferences_Textures_6_0.png" rename "{origin_model_path}{id}\\Output\\character\\FileReferences_Textures_6_0.png" "{modelname_}{version}_6.png"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\FileReferences_Textures_7_0.png" rename "{origin_model_path}{id}\\Output\\character\\FileReferences_Textures_7_0.png" "{modelname_}{version}_7.png"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\textures_$values_0_0.png" rename "{origin_model_path}{id}\\Output\\character\\textures_$values_0_0.png" "{modelname_}{version}_0.png"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\textures_$values_1_0.png" rename "{origin_model_path}{id}\\Output\\character\\textures_$values_1_0.png" "{modelname_}{version}_1.png"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\textures_$values_2_0.png" rename "{origin_model_path}{id}\\Output\\character\\textures_$values_2_0.png" "{modelname_}{version}_2.png"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\textures_$values_3_0.png" rename "{origin_model_path}{id}\\Output\\character\\textures_$values_3_0.png" "{modelname_}{version}_3.png"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\textures_$values_4_0.png" rename "{origin_model_path}{id}\\Output\\character\\textures_$values_4_0.png" "{modelname_}{version}_4.png"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\textures_$values_5_0.png" rename "{origin_model_path}{id}\\Output\\character\\textures_$values_5_0.png" "{modelname_}{version}_5.png"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\textures_$values_6_0.png" rename "{origin_model_path}{id}\\Output\\character\\textures_$values_6_0.png" "{modelname_}{version}_6.png"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\textures_$values_7_0.png" rename "{origin_model_path}{id}\\Output\\character\\textures_$values_7_0.png" "{modelname_}{version}_7.png"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\textures_0_0.png" rename "{origin_model_path}{id}\\Output\\character\\textures_0_0.png" "{modelname_}{version}_0.png"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\textures_1_0.png" rename "{origin_model_path}{id}\\Output\\character\\textures_1_0.png" "{modelname_}{version}_1.png"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\textures_2_0.png" rename "{origin_model_path}{id}\\Output\\character\\textures_2_0.png" "{modelname_}{version}_2.png"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\textures_3_0.png" rename "{origin_model_path}{id}\\Output\\character\\textures_3_0.png" "{modelname_}{version}_3.png"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\textures_4_0.png" rename "{origin_model_path}{id}\\Output\\character\\textures_4_0.png" "{modelname_}{version}_4.png"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\textures_5_0.png" rename "{origin_model_path}{id}\\Output\\character\\textures_5_0.png" "{modelname_}{version}_5.png"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\textures_6_0.png" rename "{origin_model_path}{id}\\Output\\character\\textures_6_0.png" "{modelname_}{version}_6.png"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\textures_7_0.png" rename "{origin_model_path}{id}\\Output\\character\\textures_7_0.png" "{modelname_}{version}_7.png"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\FileReferences_Physics_0.json" rename "{origin_model_path}{id}\\Output\\character\\FileReferences_Physics_0.json" "{modelname_}{version}.physics.json"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\physics_0.json" rename "{origin_model_path}{id}\\Output\\character\\physics_0.json" "{modelname_}{version}.physics.json"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\{modelname_}{version}_0.png" move "{origin_model_path}{id}\\Output\\character\\{modelname_}{version}_0.png" "{origin_model_path}{id}\\Output\\character\\{modelname_}{version}.{w}"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\{modelname_}{version}_1.png" move "{origin_model_path}{id}\\Output\\character\\{modelname_}{version}_1.png" "{origin_model_path}{id}\\Output\\character\\{modelname_}{version}.{w}"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\{modelname_}{version}_2.png" move "{origin_model_path}{id}\\Output\\character\\{modelname_}{version}_2.png" "{origin_model_path}{id}\\Output\\character\\{modelname_}{version}.{w}"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\{modelname_}{version}_3.png" move "{origin_model_path}{id}\\Output\\character\\{modelname_}{version}_3.png" "{origin_model_path}{id}\\Output\\character\\{modelname_}{version}.{w}"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\{modelname_}{version}_4.png" move "{origin_model_path}{id}\\Output\\character\\{modelname_}{version}_4.png" "{origin_model_path}{id}\\Output\\character\\{modelname_}{version}.{w}"', shell=True)
    subprocess.run(f'if exist "{origin_model_path}{id}\\Output\\character\\{modelname_}{version}_5.png" move "{origin_model_path}{id}\\Output\\character\\{modelname_}{version}_5.png" "{origin_model_path}{id}\\Output\\character\\{modelname_}{version}.{w}"', shell=True)
    subprocess.run(f'move "{origin_model_path}{id}\\Output\\character\\*" "{vtuberstudio_models_path}\\{modelname_}{version}\\"', shell=True)
    subprocess.run(f'move "{origin_model_path}{id}\\Output\\character\\{modelname_}{version}.{w}\\*" "{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.{w}\\"', shell=True)
    vtuberstudio_ico_path = f'{vtuberstudio_models_path}{modelname_}{version}\\icon.ico'
    model3_location = f'{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.model3.json'
    model1_location = f'{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.model1.json'
    vtube_location = f'{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.vtube.json'
    if not os.path.exists(vtube_location):
        # Read the JSON file
        print(f'[ Writing ] ------------------------\n {vtube_location}')
        if os.path.exists(model3_location):
            model_version = f"{modelname_}{version}.model3.json"
        else:
            model_version = f"{modelname_}{version}.model1.json"
        if os.path.exists(model3_location):
            # Change folder icon
            change_folder_icon(ico_folder_path, vtuberstudio_ico_path)
            data = {
                "Version": 1,
                "Name": f"{modelname_}{version}",
                "FileReferences": {
                    "Icon": "icon.png",
                    "Model": model_version,
                }
            }
            # Writing to sample.json
            with open(vtube_location, 'w', encoding='utf-8') as file:
                json.dump(data, file, indent=4, ensure_ascii=False)
    if os.path.exists(model3_location):
        # Read the JSON file
        print(f'[ Opening ] ------------------------\n {model3_location}')
        data = json
        with codecs.open(model3_location, encoding='utf-8-sig') as file:
            try:
                data = json.load(file)
            except UnicodeDecodeError:
                # Retry opening the file with UTF-8 encoding
                file.seek(0)
                content = file.read()
                # Decode Unicode escape sequences
                content_decoded = codecs.decode(content, 'unicode-escape')
                data = json.loads(content_decoded, encoding='utf-8-sig')
            print('Json loaded')

        # Update the "Moc" array Motions
        if 'FileReferences' not in data:
            print('Set MOC')
            data['model'] = f"{modelname_}{version}.moc"
        else:
            print('Set MOC3')
            data['FileReferences']['Moc'] = f"{modelname_}{version}.moc3"

        if 'Motions' not in data['FileReferences']:
            print('Set Motions')
        else:
            print('Set Motions')
            data['FileReferences']['Motions'] = {}
        # Update the "textures" array
        # Check if physics.json exists in the folder
        print('Set Textures')
        if os.path.exists(f"{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}_{version}_0.png"):
            # Set Physics as a string
            data['FileReferences']['Textures'] = [
                f'{modelname_}{version}.{w}/{modelname_}_{version}_0.png'
            ]
        if os.path.exists(f"{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.{w}\\{modelname_}{version}_7.png"):
            # Set Physics as a string
            print('Textures is 8')
            data['FileReferences']['Textures'] = [
                f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                f'{modelname_}{version}.{w}/{modelname_}{version}_1.png',
                f'{modelname_}{version}.{w}/{modelname_}{version}_2.png',
                f'{modelname_}{version}.{w}/{modelname_}{version}_3.png',
                f'{modelname_}{version}.{w}/{modelname_}{version}_4.png',
                f'{modelname_}{version}.{w}/{modelname_}{version}_5.png',
                f'{modelname_}{version}.{w}/{modelname_}{version}_6.png',
                f'{modelname_}{version}.{w}/{modelname_}{version}_7.png'
            ]
        else:
            if os.path.exists(f"{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.{w}\\{modelname_}{version}_6.png"):
                # Set Physics as a string
                print('Textures is 7')
                if 'FileReferences' not in data:
                    print('Set MOC : Textures is 7')
                    data['textures'] = [
                        f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                        f'{modelname_}{version}.{w}/{modelname_}{version}_1.png',
                        f'{modelname_}{version}.{w}/{modelname_}{version}_2.png',
                        f'{modelname_}{version}.{w}/{modelname_}{version}_3.png',
                        f'{modelname_}{version}.{w}/{modelname_}{version}_4.png',
                        f'{modelname_}{version}.{w}/{modelname_}{version}_5.png',
                        f'{modelname_}{version}.{w}/{modelname_}{version}_6.png'
                    ]
                else:
                    print('Set MOC3 : Textures is 7')
                    data['FileReferences']['Textures'] = [
                        f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                        f'{modelname_}{version}.{w}/{modelname_}{version}_1.png',
                        f'{modelname_}{version}.{w}/{modelname_}{version}_2.png',
                        f'{modelname_}{version}.{w}/{modelname_}{version}_3.png',
                        f'{modelname_}{version}.{w}/{modelname_}{version}_4.png',
                        f'{modelname_}{version}.{w}/{modelname_}{version}_5.png',
                        f'{modelname_}{version}.{w}/{modelname_}{version}_6.png'
                    ]
            else:
                if os.path.exists(f"{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.{w}\\{modelname_}{version}_5.png"):
                    # Set Physics as a string
                    print('Textures is 6')
                    if 'FileReferences' not in data:
                        print('Set MOC : Textures is 6')
                        data['textures'] = [
                            f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                            f'{modelname_}{version}.{w}/{modelname_}{version}_1.png',
                            f'{modelname_}{version}.{w}/{modelname_}{version}_2.png',
                            f'{modelname_}{version}.{w}/{modelname_}{version}_3.png',
                            f'{modelname_}{version}.{w}/{modelname_}{version}_4.png',
                            f'{modelname_}{version}.{w}/{modelname_}{version}_5.png'
                        ]
                    else:
                        print('Set MOC3 : Textures is 6')
                        data['FileReferences']['Textures'] = [
                            f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                            f'{modelname_}{version}.{w}/{modelname_}{version}_1.png',
                            f'{modelname_}{version}.{w}/{modelname_}{version}_2.png',
                            f'{modelname_}{version}.{w}/{modelname_}{version}_3.png',
                            f'{modelname_}{version}.{w}/{modelname_}{version}_4.png',
                            f'{modelname_}{version}.{w}/{modelname_}{version}_5.png'
                        ]
                else:
                    print('Textures is not 6')
                    if os.path.exists(f"{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.{w}\\{modelname_}{version}_4.png"):
                        # Set Physics as a string
                        print('Textures is 5')
                        if 'FileReferences' not in data:
                            print('Set MOC : Textures is 5')
                            data['textures'] = [
                                f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                                f'{modelname_}{version}.{w}/{modelname_}{version}_1.png',
                                f'{modelname_}{version}.{w}/{modelname_}{version}_2.png',
                                f'{modelname_}{version}.{w}/{modelname_}{version}_3.png',
                                f'{modelname_}{version}.{w}/{modelname_}{version}_4.png'
                            ]
                        else:
                            print('Set MOC3 : Textures is 5')
                            data['FileReferences']['Textures'] = [
                                f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                                f'{modelname_}{version}.{w}/{modelname_}{version}_1.png',
                                f'{modelname_}{version}.{w}/{modelname_}{version}_2.png',
                                f'{modelname_}{version}.{w}/{modelname_}{version}_3.png',
                                f'{modelname_}{version}.{w}/{modelname_}{version}_4.png'
                            ]
                    else:
                        print('Textures is not 5')
                        if os.path.exists(f"{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.{w}\\{modelname_}{version}_3.png"):
                            # Set Physics as a string
                            print('Textures is 4')
                            if 'FileReferences' not in data:
                                print('Set MOC : Textures is 4')
                                data['textures'] = [
                                    f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                                    f'{modelname_}{version}.{w}/{modelname_}{version}_1.png',
                                    f'{modelname_}{version}.{w}/{modelname_}{version}_2.png',
                                    f'{modelname_}{version}.{w}/{modelname_}{version}_3.png'
                                ]
                            else:
                                print('Set MOC3 : Textures is 4')
                                data['FileReferences']['Textures'] = [
                                    f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                                    f'{modelname_}{version}.{w}/{modelname_}{version}_1.png',
                                    f'{modelname_}{version}.{w}/{modelname_}{version}_2.png',
                                    f'{modelname_}{version}.{w}/{modelname_}{version}_3.png'
                                ]
                        else:
                            print('Textures is not 4')
                            if os.path.exists(f"{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.{w}\\{modelname_}{version}_2.png"):
                                # Set Physics as a string
                                print('Textures is 3')
                                if 'FileReferences' not in data:
                                    print('Set MOC : Textures is 3')
                                    data['textures'] = [
                                        f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                                        f'{modelname_}{version}.{w}/{modelname_}{version}_1.png',
                                        f'{modelname_}{version}.{w}/{modelname_}{version}_2.png'
                                    ]
                                else:
                                    print('Set MOC3 : Textures is 3')
                                    data['FileReferences']['Textures'] = [
                                        f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                                        f'{modelname_}{version}.{w}/{modelname_}{version}_1.png',
                                        f'{modelname_}{version}.{w}/{modelname_}{version}_2.png'
                                    ]
                            else:
                                print('Textures is not 3')
                                if os.path.exists(f"{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.{w}\\{modelname_}{version}_1.png"):
                                    # Set Physics as a string
                                    print('Textures is 2')
                                    if 'FileReferences' not in data:
                                        print('Set MOC : Textures is 2')
                                        data['textures'] = [
                                            f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                                            f'{modelname_}{version}.{w}/{modelname_}{version}_1.png'
                                        ]
                                    else:
                                        print('Set MOC3 : Textures is 2')
                                        data['FileReferences']['Textures'] = [
                                            f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                                            f'{modelname_}{version}.{w}/{modelname_}{version}_1.png'
                                        ]
                                else:
                                    print('Textures is not 2')
                                    if os.path.exists(f"{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.{w}\\{modelname_}{version}_0.png"):
                                        # Set Physics as a string
                                        print('Textures is 1')
                                        if 'FileReferences' not in data:
                                            print('Set MOC : Textures is 1')
                                            data['textures'] = [
                                                f'{modelname_}{version}.{w}/{modelname_}{version}_0.png'
                                            ]
                                        else:
                                            print('Set MOC3 : Textures is 1')
                                            data['FileReferences']['Textures'] = [
                                                f'{modelname_}{version}.{w}/{modelname_}{version}_0.png'
                                            ]
                                    else:
                                        print('Textures is not 1')
        # Check if physics.json exists in the folder
        print('Set Physics')
        if os.path.exists(f"{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.physics.json"):
            # Set Physics as a string
            data['FileReferences']['Physics'] = f"{modelname_}{version}.physics.json"
            if 'PhysicsV2' not in data['FileReferences']:
                print('This model does not have PhysicsV2')
            else:
                data['FileReferences']['PhysicsV2']['File'] = f"{modelname_}{version}.physics.json"


        # Write the modified dictionary back to the JSON file
        with open(f'{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.model3.json', 'w', encoding='utf-8') as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
        print('\nYour live2d model is MOC3\n')
    else:
        if os.path.exists(model1_location):
            # Read the JSON file
            print(f'[ Opening ] ------------------------\n {model1_location}')
            with codecs.open(model1_location, encoding='utf-8-sig') as file:
                try:
                    data = json.load(file)
                except UnicodeDecodeError:
                    # Retry opening the file with UTF-8 encoding
                    file.seek(0)
                    content = file.read()
                    # Decode Unicode escape sequences
                    content_decoded = codecs.decode(content, 'unicode-escape')
                    data = json.loads(content_decoded, encoding='utf-8-sig')
                print('Json loaded')

            # Update the "Moc" array
            if 'FileReferences' not in data:
                print('Set MOC')
                data['model'] = f"{modelname_}{version}.moc"
            else:
                print('Set MOC3')
                data['FileReferences']['Moc'] = f"{modelname_}{version}.moc3"

            if 'motions' not in data:
                print('Set Motions')
            else:
                print('Set Motions')
                data['motions'] = {}
            # Update the "textures" array
            # Check if physics.json exists in the folder
            print('Set Textures')
            if os.path.exists(f"{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}_{version}_0.png"):
                # Set Physics as a string
                data['FileReferences']['Textures'] = [
                    f'{modelname_}{version}.{w}/{modelname_}_{version}_0.png'
                ]
            if os.path.exists(f"{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.{w}\\{modelname_}{version}_7.png"):
                # Set Physics as a string
                print('Textures is 8')
                data['FileReferences']['Textures'] = [
                    f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                    f'{modelname_}{version}.{w}/{modelname_}{version}_1.png',
                    f'{modelname_}{version}.{w}/{modelname_}{version}_2.png',
                    f'{modelname_}{version}.{w}/{modelname_}{version}_3.png',
                    f'{modelname_}{version}.{w}/{modelname_}{version}_4.png',
                    f'{modelname_}{version}.{w}/{modelname_}{version}_5.png',
                    f'{modelname_}{version}.{w}/{modelname_}{version}_6.png',
                    f'{modelname_}{version}.{w}/{modelname_}{version}_7.png'
                ]
            else:
                if os.path.exists(f"{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.{w}\\{modelname_}{version}_6.png"):
                    # Set Physics as a string
                    print('Textures is 7')
                    if 'FileReferences' not in data:
                        print('Set MOC : Textures is 7')
                        data['textures'] = [
                            f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                            f'{modelname_}{version}.{w}/{modelname_}{version}_1.png',
                            f'{modelname_}{version}.{w}/{modelname_}{version}_2.png',
                            f'{modelname_}{version}.{w}/{modelname_}{version}_3.png',
                            f'{modelname_}{version}.{w}/{modelname_}{version}_4.png',
                            f'{modelname_}{version}.{w}/{modelname_}{version}_5.png',
                            f'{modelname_}{version}.{w}/{modelname_}{version}_6.png'
                        ]
                    else:
                        print('Set MOC3 : Textures is 7')
                        data['FileReferences']['Textures'] = [
                            f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                            f'{modelname_}{version}.{w}/{modelname_}{version}_1.png',
                            f'{modelname_}{version}.{w}/{modelname_}{version}_2.png',
                            f'{modelname_}{version}.{w}/{modelname_}{version}_3.png',
                            f'{modelname_}{version}.{w}/{modelname_}{version}_4.png',
                            f'{modelname_}{version}.{w}/{modelname_}{version}_5.png',
                            f'{modelname_}{version}.{w}/{modelname_}{version}_6.png'
                        ]
                else:
                    if os.path.exists(f"{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.{w}\\{modelname_}{version}_5.png"):
                        # Set Physics as a string
                        print('Textures is 6')
                        if 'FileReferences' not in data:
                            print('Set MOC : Textures is 6')
                            data['textures'] = [
                                f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                                f'{modelname_}{version}.{w}/{modelname_}{version}_1.png',
                                f'{modelname_}{version}.{w}/{modelname_}{version}_2.png',
                                f'{modelname_}{version}.{w}/{modelname_}{version}_3.png',
                                f'{modelname_}{version}.{w}/{modelname_}{version}_4.png',
                                f'{modelname_}{version}.{w}/{modelname_}{version}_5.png'
                            ]
                        else:
                            print('Set MOC3 : Textures is 6')
                            data['FileReferences']['Textures'] = [
                                f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                                f'{modelname_}{version}.{w}/{modelname_}{version}_1.png',
                                f'{modelname_}{version}.{w}/{modelname_}{version}_2.png',
                                f'{modelname_}{version}.{w}/{modelname_}{version}_3.png',
                                f'{modelname_}{version}.{w}/{modelname_}{version}_4.png',
                                f'{modelname_}{version}.{w}/{modelname_}{version}_5.png'
                            ]
                    else:
                        print('Textures is not 6')
                        if os.path.exists(f"{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.{w}\\{modelname_}{version}_4.png"):
                            # Set Physics as a string
                            print('Textures is 5')
                            if 'FileReferences' not in data:
                                print('Set MOC : Textures is 5')
                                data['textures'] = [
                                    f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                                    f'{modelname_}{version}.{w}/{modelname_}{version}_1.png',
                                    f'{modelname_}{version}.{w}/{modelname_}{version}_2.png',
                                    f'{modelname_}{version}.{w}/{modelname_}{version}_3.png',
                                    f'{modelname_}{version}.{w}/{modelname_}{version}_4.png'
                                ]
                            else:
                                print('Set MOC3 : Textures is 5')
                                data['FileReferences']['Textures'] = [
                                    f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                                    f'{modelname_}{version}.{w}/{modelname_}{version}_1.png',
                                    f'{modelname_}{version}.{w}/{modelname_}{version}_2.png',
                                    f'{modelname_}{version}.{w}/{modelname_}{version}_3.png',
                                    f'{modelname_}{version}.{w}/{modelname_}{version}_4.png'
                                ]
                        else:
                            print('Textures is not 5')
                            if os.path.exists(f"{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.{w}\\{modelname_}{version}_3.png"):
                                # Set Physics as a string
                                print('Textures is 4')
                                if 'FileReferences' not in data:
                                    print('Set MOC : Textures is 4')
                                    data['textures'] = [
                                        f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                                        f'{modelname_}{version}.{w}/{modelname_}{version}_1.png',
                                        f'{modelname_}{version}.{w}/{modelname_}{version}_2.png',
                                        f'{modelname_}{version}.{w}/{modelname_}{version}_3.png'
                                    ]
                                else:
                                    print('Set MOC3 : Textures is 4')
                                    data['FileReferences']['Textures'] = [
                                        f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                                        f'{modelname_}{version}.{w}/{modelname_}{version}_1.png',
                                        f'{modelname_}{version}.{w}/{modelname_}{version}_2.png',
                                        f'{modelname_}{version}.{w}/{modelname_}{version}_3.png'
                                    ]
                            else:
                                print('Textures is not 4')
                                if os.path.exists(f"{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.{w}\\{modelname_}{version}_2.png"):
                                    # Set Physics as a string
                                    print('Textures is 3')
                                    if 'FileReferences' not in data:
                                        print('Set MOC : Textures is 3')
                                        data['textures'] = [
                                            f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                                            f'{modelname_}{version}.{w}/{modelname_}{version}_1.png',
                                            f'{modelname_}{version}.{w}/{modelname_}{version}_2.png'
                                        ]
                                    else:
                                        print('Set MOC3 : Textures is 3')
                                        data['FileReferences']['Textures'] = [
                                            f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                                            f'{modelname_}{version}.{w}/{modelname_}{version}_1.png',
                                            f'{modelname_}{version}.{w}/{modelname_}{version}_2.png'
                                        ]
                                else:
                                    print('Textures is not 3')
                                    if os.path.exists(f"{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.{w}\\{modelname_}{version}_1.png"):
                                        # Set Physics as a string
                                        print('Textures is 2')
                                        if 'FileReferences' not in data:
                                            print('Set MOC : Textures is 2')
                                            data['textures'] = [
                                                f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                                                f'{modelname_}{version}.{w}/{modelname_}{version}_1.png'
                                            ]
                                        else:
                                            print('Set MOC3 : Textures is 2')
                                            data['FileReferences']['Textures'] = [
                                                f'{modelname_}{version}.{w}/{modelname_}{version}_0.png',
                                                f'{modelname_}{version}.{w}/{modelname_}{version}_1.png'
                                            ]
                                    else:
                                        print('Textures is not 2')
                                        if os.path.exists(f"{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.{w}\\{modelname_}{version}_0.png"):
                                            # Set Physics as a string
                                            print('Textures is 1')
                                            if 'FileReferences' not in data:
                                                print('Set MOC : Textures is 1')
                                                data['textures'] = [
                                                    f'{modelname_}{version}.{w}/{modelname_}{version}_0.png'
                                                ]
                                            else:
                                                print('Set MOC3 : Textures is 1')
                                                data['FileReferences']['Textures'] = [
                                                    f'{modelname_}{version}.{w}/{modelname_}{version}_0.png'
                                                ]
                                        else:
                                            print('Textures is not 1')
            # Check if physics.json exists in the folder
            if os.path.exists(f"{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.physics.json"):
                # Set Physics as a string
                print('Set Physics')
                data['physics'] = f"{modelname_}{version}.physics.json"
                if 'PhysicsV2' not in data:
                    print('This model does not have PhysicsV2')
                else:
                    data['PhysicsV2']['File'] = f"{modelname_}{version}.physics.json"
            else:
                print('Physics Not Found')


            # Write the modified dictionary back to the JSON file
            with open(f'{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.model1.json', 'w', encoding='utf-8') as file:
                json.dump(data, file, indent=4, ensure_ascii=False)
            print('\nYour live2d model is MOC1\n')
        else:
            print("File not found:", model1_location)
            print("File not found:", model3_location)

    # Output
    print("-------------------------------------- # Your live2d model is ready!")

# try:
#     if os.path.exists(f'{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.model3.json'):
#         duplicate_err = True
#         print('We found a duplicate version of the Live2D_3 Model.')
#     if os.path.exists(f'{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.model1.json'):
#         duplicate_err = True
#         print('We found a duplicate version of the Live2D_1 Model.')
#         print('Please try to change the model version and try again.')
# except:
#     if os.path.exists(f'{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.model3.json'):
#         duplicate_err = True
#         print('We found a duplicate version of the Live2D_3 Model.')
#         sys.exit()
#     if os.path.exists(f'{vtuberstudio_models_path}\\{modelname_}{version}\\{modelname_}{version}.model1.json'):
#         duplicate_err = True
#         print('We found a duplicate version of the Live2D_1 Model.')
#         print('Please try to change the model version and try again.')
#         sys.exit()


# Origin code

# import argparse
# parser = argparse.ArgumentParser()
# parser.add_argument("-v", "--verbosity", action="count", default=0, help="increase output verbosity")
# parser.add_argument("-c", "--config", help="config.json")
# parser.add_argument("target_lpk", help="path to lpk file")
# parser.add_argument("output_dir", help="directory to store result")
# loglevels = ["FATAL", "INFO", "DEBUG"]

# if __name__ == "__main__":
#     args = parser.parse_args()

#     verbosity = args.verbosity if args.verbosity < len(loglevels) else len(loglevels) -1
#     loglevel=loglevels[verbosity]

#     logging.basicConfig(level=loglevel, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
#     loader = LpkLoader(args.target_lpk, args.config)

#     loader.extract(args.output_dir)
