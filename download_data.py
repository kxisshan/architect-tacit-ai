import os
import requests
from urllib.parse import urlparse, parse_qs
from youtube_transcript_api import YouTubeTranscriptApi
from youtube_transcript_api.formatters import TextFormatter

# 1. Define the URLs
YOUTUBE_URLS = [
    "https://www.youtube.com/watch?v=ulqpUl4k0jw",
    "https://www.youtube.com/watch?v=TY_aB4TLsUA",
    "https://www.youtube.com/watch?v=t5-L33giGVQ",
    "https://www.youtube.com/watch?v=1XPD5BFP9tE",
    "https://www.youtube.com/watch?v=IAZ7kZTtCr0",
    "https://www.youtube.com/watch?v=KkBpdxqBdac",
    "https://www.youtube.com/watch?v=BK6nh1GFUjw",
    "https://www.youtube.com/watch?v=PGYDOK6-oyo",
    "https://www.youtube.com/watch?v=76VHf4guGNo",
    "https://www.youtube.com/watch?v=CJD9yN5O-9g"
]

PDF_URLS = [
    "https://www.fau.edu/facilities/documents/macarthur-mp-folder/architectural-design-guidelines.pdf",
    "https://forms.hr.duke.edu/media/fmd/Duke-Architectural-Design-Guidelines2018.pdf",
    "https://www.unk.edu/uvillage/_files/design-guidelines.pdf",
    "https://afcf.umaryland.edu/ebid_public/uploads/January%202021%20Design%20Guidelines%20and%20Construction%20Standards.pdf",
    "https://umaec.umich.edu/desguide/effectiveDate/DesignGuidelines201408.pdf",
    "https://www.wm.edu/offices/architect/design-construction/references/_documents/tech-standards/technical-standards-edition-2.1.pdf",
    "https://assets.system.tamus.edu/files/fpc/pdf/FacilityDesignGuidelines.pdf",
    "https://www.northwestern.edu/facilities/docs/design-guidelines-1.pdf",
    "https://fpm.usc.edu/wp-content/uploads/2025/05/USC-Facility-Design-Guidelines-30APR25-1.pdf",
    "https://www.ship.edu/globalassets/facilities/su-design-guidelines.pdf",
    "https://campserv.emory.edu/_includes/documents/campus_design_guidelines_2012.pdf",
    "https://buildingbama.ua.edu/wp-content/uploads/2024/03/UA-Architectural-Guidelines.pdf",
    "https://www.msudenver.edu/wp-content/uploads/2021/07/2016_1123_MSUDesignGuidelines_Final-Revised08-29-17.pdf",
    "https://www.lsu.edu/pdc/files/lsu_site_and_landscape_standards.pdf",
    "https://cpla.fpm.wisc.edu/wp-content/uploads/sites/20/2018/09/UW-MadisonCampusDesignGuidelines-Aug2017-web.pdf"
]

DATA_DIR = "./data"
os.makedirs(DATA_DIR, exist_ok=True)

def extract_video_id(url):
    """Extracts the 11-character video ID from a YouTube URL."""
    parsed_url = urlparse(url)
    if parsed_url.hostname == 'youtu.be':
        return parsed_url.path[1:]
    if parsed_url.hostname in ('www.youtube.com', 'youtube.com'):
        if parsed_url.path == '/watch':
            return parse_qs(parsed_url.query)['v'][0]
    return None

def download_transcripts():
    print("\n🎥 --- DOWNLOADING YOUTUBE TRANSCRIPTS ---")
    formatter = TextFormatter()
    
    for i, url in enumerate(YOUTUBE_URLS):
        video_id = extract_video_id(url)
        if not video_id:
            print(f"❌ Could not extract video ID from {url}")
            continue
            
        try:
            # 1. Fetch the list of all available transcripts for the video
            transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
            
            try:
                # 2. Try to grab the manually created English subtitles first
                transcript_data = transcript_list.find_manually_created_transcript(['en']).fetch()
            except:
                # 3. If no manual ones exist, fall back to the auto-generated ones
                transcript_data = transcript_list.find_generated_transcript(['en']).fetch()
                
            text_formatted = formatter.format_transcript(transcript_data)
            
            # Save to a text file in the data folder
            filename = f"{DATA_DIR}/transcript_{i+1}_{video_id}.txt"
            with open(filename, "w", encoding="utf-8") as f:
                f.write(f"Source URL: {url}\n\n")
                f.write(text_formatted)
                
            print(f"✅ Success: Downloaded transcript {i+1}/10")
            
        except Exception as e:
            print(f"❌ Failed to download transcript for {url} | Reason: {e}")

def download_pdfs():
    print("\n📄 --- DOWNLOADING BUILDING CODE PDFs ---")
    # We use a User-Agent header to pretend we are a web browser. 
    # Otherwise, university firewalls might block the script.
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    
    for i, url in enumerate(PDF_URLS):
        try:
            # Clean up the file name to just the PDF name, or give it a fallback name
            filename = url.split('/')[-1].replace('%20', '_')
            if not filename.endswith('.pdf'):
                filename = f"university_guideline_{i+1}.pdf"
                
            filepath = os.path.join(DATA_DIR, filename)
            
            # Stream the download so we don't overwhelm the RAM on large PDFs
            response = requests.get(url, headers=headers, stream=True, timeout=15)
            response.raise_for_status() # Check for 404 or 403 errors
            
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
                    
            print(f"✅ Success: Downloaded {filename} ({i+1}/15)")
            
        except requests.exceptions.HTTPError as err:
            print(f"❌ HTTP Error for PDF {i+1}: {err}")
        except Exception as e:
            print(f"❌ Failed to download PDF {i+1} | Reason: {e}")

if __name__ == "__main__":
    print("🚀 Starting Data Scraping Process...")
    download_transcripts()
    # download_pdfs()
    print("\n🎉 All done! Check your 'data' folder.")