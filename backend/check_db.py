
from pymongo import MongoClient
import asyncio

async def check():
    client = MongoClient('mongodb://localhost:27017/')
    db = client['video_copy_detection']
    videos = list(db.videos.find({}))
    print('Total videos:', len(videos))
    for v in videos:
        print(v.get('title'), v.get('status'))

if __name__ == '__main__':
    asyncio.run(check())

