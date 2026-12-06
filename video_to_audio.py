import os
import subprocess

files = os.listdir("videos (Java & DSA)")
for file in files :
    if "_480p" in file :
        name = file.split("_480p")[0]
    else :
        name = file.split("_480P")[0]

    # print(name)
    
    subprocess.run(["ffmpeg","-i",f"videos (Java & DSA)/{file}",f"audios/{name}.mp3"])
    
    print(f"{name}.mp4 converted to {name}.mp3")