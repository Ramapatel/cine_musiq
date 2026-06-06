import mysql.connector
import os
from dotenv import load_dotenv
from pymongo import MongoClient

load_dotenv()

# Actor biographies dictionary
actor_bios = {
    "Shah Rukh Khan": "Shah Rukh Khan, often called the 'King of Bollywood', is one of the most successful and influential actors in Indian cinema. Known for his romantic roles and charismatic screen presence, he has appeared in over 80 films and won numerous awards including 14 Filmfare Awards.",

    "Salman Khan": "Salman Khan is one of Bollywood's biggest superstars, known for his action-packed films and massive fan following. With a career spanning over three decades, he has delivered numerous blockbusters and is also recognized for his philanthropic work through Being Human Foundation.",

    "Aamir Khan": "Aamir Khan, known as 'Mr. Perfectionist', is renowned for his dedication to roles and choosing socially relevant films. He has delivered several critically acclaimed and commercially successful films including Lagaan, Taare Zameen Par, and Dangal.",

    "Hrithik Roshan": "Hrithik Roshan is known for his dancing skills, versatile acting, and Greek god looks. He made a blockbuster debut with Kaho Naa... Pyaar Hai and has since starred in numerous successful films spanning different genres.",

    "Ranveer Singh": "Ranveer Singh is one of Bollywood's most energetic and versatile actors, known for his dedication to roles and flamboyant personality. He has delivered powerful performances in films like Padmaavat, Gully Boy, and Rocky Aur Rani Kii Prem Kahaani.",

    "Ranbir Kapoor": "Ranbir Kapoor is one of Bollywood's most versatile and critically acclaimed actors, known for his nuanced performances and choice of diverse roles. Coming from the legendary Kapoor family, he has established himself as a powerhouse performer with films like Rockstar, Barfi!, and Animal.",

    "Vicky Kaushal": "Vicky Kaushal is one of Bollywood's most talented contemporary actors, known for his intense performances and method acting. He won the National Film Award for Uri: The Surgical Strike and has impressed critics with roles in Masaan, Raazi, and Sardar Udham.",

    "Akshay Kumar": "Akshay Kumar, born Rajiv Hari Om Bhatia, is one of Bollywood's most prolific actors and a martial arts expert. Known as 'Khiladi Kumar' for his action-packed roles, he is celebrated for his versatility, discipline, and choosing socially relevant films.",

    "Deepika Padukone": "Deepika Padukone is one of Bollywood's highest-paid and most influential actresses. From her debut in Om Shanti Om to powerful performances in Padmaavat, Piku, and Chhapaak, she has established herself as a leading lady in Indian cinema.",

    "Priyanka Chopra": "Priyanka Chopra Jonas is a global icon who has successfully transitioned from Bollywood to Hollywood. A former Miss World, she has won numerous accolades including a National Film Award and five Filmfare Awards.",

    "Katrina Kaif": "Katrina Kaif is one of Bollywood's most successful actresses, known for her dancing prowess and screen presence. Despite being a non-native Hindi speaker, she has become one of the industry's biggest stars with films like Ek Tha Tiger and Tiger Zinda Hai.",

    "Alia Bhatt": "Alia Bhatt is one of the most talented and versatile actresses of her generation. With critically acclaimed performances in Highway, Raazi, and Gangubai Kathiawadi, she has established herself as a powerhouse performer.",

    "Kareena Kapoor Khan": "Kareena Kapoor Khan, from the legendary Kapoor family, is one of Bollywood's most popular and versatile actresses. Known for iconic roles in Jab We Met, 3 Idiots, and Tanu Weds Manu, she has maintained her stardom for over two decades.",

    "Vidya Balan": "Vidya Balan is known for pioneering a change in portrayal of women in Hindi cinema with strong female-centric films. Her performances in Kahaani, The Dirty Picture, and Tumhari Sulu have won her numerous awards including a National Film Award.",

    "Kangana Ranaut": "Kangana Ranaut is a fearless and outspoken actress known for powerful performances in Queen, Tanu Weds Manu Returns, and Manikarnika. She has won four National Film Awards and is recognized for her dedication to craft.",

    "Rashmika Mandanna": "Rashmika Mandanna is one of Indian cinema's rising superstars, working across Telugu, Kannada, Tamil, and Hindi films. Known as 'National Crush', she gained pan-India fame with Pushpa and Animal, showcasing her versatility and screen presence.",

    "Kriti Sanon": "Kriti Sanon is a talented actress who has established herself in Bollywood with her performances in films like Bareilly Ki Barfi, Luka Chuppi, and Mimi, for which she won the National Film Award.",

    "Shraddha Kapoor": "Shraddha Kapoor is a popular actress and singer known for her roles in Aashiqui 2, Ek Villain, and Stree. She is one of the highest-paid actresses in India and has a massive fan following.",

    "Varun Dhawan": "Varun Dhawan, son of director David Dhawan, is one of the leading actors of his generation. Known for his energetic performances and dancing skills, he has delivered hits like Badlapur, Badrinath Ki Dulhania, and October.",

    "Sidharth Malhotra": "Sidharth Malhotra made his debut with Student of the Year and has since starred in various successful films. He received critical acclaim for his portrayal of Captain Vikram Batra in Shershaah.",

    "Rajkummar Rao": "Rajkummar Rao is one of Bollywood's finest actors, known for his versatility and dedication to roles. From Shahid to Newton to Stree, he has consistently delivered powerful performances earning him a National Film Award.",

    "Ayushmann Khurrana": "Ayushmann Khurrana is known for choosing unconventional, socially relevant films. From Vicky Donor to Andhadhun to Article 15, he has carved a unique niche for himself in Bollywood.",

    "Kartik Aaryan": "Kartik Aaryan is one of the most popular young actors in Bollywood, known for his comic timing and monologues. He has delivered successful films like Sonu Ke Titu Ki Sweety, Bhool Bhulaiyaa 2, and Chandu Champion.",

    "Tiger Shroff": "Tiger Shroff is known for his exceptional martial arts skills, acrobatics, and dancing abilities. He has carved a niche in action films with franchises like Baaghi and has impressed audiences with his dedication to fitness.",

    "John Abraham": "John Abraham is a former model turned actor known for his action roles and fitness. He has starred in successful films like Dhoom, Garam Masala, and Madras Cafe, and is also a film producer.",

    "Shahid Kapoor": "Shahid Kapoor is a versatile actor who has evolved from romantic roles to intense characters. His performances in Haider, Udta Punjab, and Kabir Singh have showcased his range as an actor.",

    "Arjun Kapoor": "Arjun Kapoor, son of producer Boney Kapoor, made his debut with Ishaqzaade and has since appeared in various films. He is known for his boy-next-door charm and performances in films like 2 States.",

    "Aditya Roy Kapur": "Aditya Roy Kapur is known for his romantic roles and muscular physique. He gained fame with Aashiqui 2 and has starred in films like Yeh Jawaani Hai Deewani and Malang.",

    "Kiara Advani": "Kiara Advani is one of the leading actresses in Bollywood, known for her performances in Kabir Singh, Shershaah, and Bhool Bhulaiyaa 2. She has quickly established herself as a bankable star.",

    "Sara Ali Khan": "Sara Ali Khan, daughter of Saif Ali Khan and Amrita Singh, made her debut with Kedarnath. Known for her bubbly personality and fitness journey, she has appeared in films like Simmba and Atrangi Re.",

    "Janhvi Kapoor": "Janhvi Kapoor, daughter of late actress Sridevi, made her debut with Dhadak. She has since appeared in films like Gunjan Saxena and Mili, showcasing her acting potential.",

    "Ananya Panday": "Ananya Panday, daughter of Chunky Panday, is one of the young actresses making her mark in Bollywood. She made her debut with Student of the Year 2 and has appeared in films like Pati Patni Aur Woh.",

    "Bhumi Pednekar": "Bhumi Pednekar made a remarkable debut with Dum Laga Ke Haisha and has since chosen diverse roles in films like Toilet: Ek Prem Katha, Bala, and Badhaai Do, establishing herself as a talented actress.",

    "Tabu": "Tabu is one of Indian cinema's finest actresses, known for her intense and nuanced performances. With a career spanning over three decades, she has won two National Film Awards and multiple Filmfare Awards.",

    "Nawazuddin Siddiqui": "Nawazuddin Siddiqui is one of the most talented actors in Indian cinema, known for his method acting and powerful performances. From Gangs of Wasseypur to Manto, he has consistently delivered stellar work.",

    "Manoj Bajpayee": "Manoj Bajpayee is a National Award-winning actor known for his intense and realistic performances. He has been a powerhouse in both commercial and parallel cinema with films like Satya, Aligarh, and The Family Man series.",

    "Pankaj Tripathi": "Pankaj Tripathi is one of the most versatile character actors in Bollywood, known for his natural acting style. He has won hearts with performances in Newton, Stree, and various web series.",

    "Boman Irani": "Boman Irani is a talented character actor known for his comic timing and villainous roles. He has appeared in numerous successful films including Munna Bhai series, 3 Idiots, and PK.",

    "Anupam Kher": "Anupam Kher is a veteran actor with over 500 films to his credit. A recipient of the Padma Shri and Padma Bhushan, he is known for his versatility and memorable performances in films like Saaransh and A Wednesday.",

    "Paresh Rawal": "Paresh Rawal is a National Award-winning actor known for his comedy and character roles. From Hera Pheri to OMG, he has been a consistent performer in Indian cinema for decades.",

    "Naseeruddin Shah": "Naseeruddin Shah is one of the finest actors in Indian cinema, known for his work in art cinema and commercial films alike. A recipient of numerous awards, he is considered a legend of parallel cinema.",

    "Jackie Shroff": "Jackie Shroff, affectionately called 'Jaggu Dada', is a veteran actor known for his distinctive voice and screen presence. He has appeared in over 200 films in a career spanning four decades.",

    "Anil Kapoor": "Anil Kapoor is a veteran actor known for his energy and youthful looks even at 60+. With a career spanning over 40 years, he has appeared in numerous blockbusters and even crossed over to Hollywood with Slumdog Millionaire.",

    "Sanjay Dutt": "Sanjay Dutt is a popular actor known for his action roles and tumultuous personal life. Despite facing legal troubles, he has delivered memorable performances in films like Munna Bhai series, Agneepath, and KGF 2.",

    "Suniel Shetty": "Suniel Shetty is known for his action films in the 90s and 2000s. He has appeared in numerous successful films including Border, Hera Pheri, and Dhadkan, and is also a successful entrepreneur.",

    "Emraan Hashmi": "Emraan Hashmi, known as the 'Serial Kisser' of Bollywood, has carved a niche with his intense performances in thriller and crime films. He has delivered hits like Gangster, The Dirty Picture, and Jannat.",

    "Farhan Akhtar": "Farhan Akhtar is a multi-talented personality - actor, director, producer, and singer. He has won acclaim for his performances in Rock On!!, Bhaag Milkha Bhaag, and directing films like Dil Chahta Hai.",
}

# Movie descriptions dictionary (popular movies)
movie_descriptions = {
    "3 Idiots": "A comedy-drama about three engineering students whose friendship and outlook on life challenges the rigid education system. The film became one of the highest-grossing Indian films of all time.",

    "Dangal": "Based on the true story of wrestler Mahavir Singh Phogat who trained his daughters to become world-class wrestlers, breaking gender stereotypes in rural India.",

    "PK": "A satirical comedy-drama about an alien who questions religious superstitions and godmen in India, starring Aamir Khan in an unforgettable performance.",

    "Bajrangi Bhaijaan": "A heartwarming story of a devout Hindu man who embarks on a journey to reunite a mute Pakistani girl with her family across the border.",

    "Sultan": "The story of a wrestler's journey from a small-town wrestling champion to a national wrestling champion, dealing with love, loss, and redemption.",

    "Tiger Zinda Hai": "An action thriller featuring RAW agent Tiger and ISI agent Zoya joining forces to rescue hostages from a terrorist organization in Iraq.",

    "Sanju": "A biographical film based on the life of Bollywood actor Sanjay Dutt, chronicling his journey through fame, addiction, and legal troubles.",

    "Padmaavat": "A period drama based on the legend of Rani Padmavati, a queen who committed jauhar to protect her honor from the invading Sultan Alauddin Khilji.",

    "Baahubali 2: The Conclusion": "The epic conclusion to the Baahubali saga, revealing why Kattappa killed Baahubali and the revenge taken by his son Mahendra Baahubali.",

    "Pathaan": "An action-packed spy thriller featuring a RAW agent who must stop a former agent turned rogue from executing a terror attack on India.",

    "Jawan": "A high-octane action thriller featuring Shah Rukh Khan in a dual role, dealing with themes of corruption, justice, and redemption.",

    "Animal": "A dark action thriller exploring the complex relationship between a son and his father, showcasing intense violence and obsessive love.",

    "Chhaava": "A historical action drama depicting the life of Chhatrapati Sambhaji Maharaj, son of the legendary Maratha king Chhatrapati Shivaji Maharaj, and his valiant fight against the Mughal Empire.",

    "Stree 2": "The sequel to the horror-comedy Stree, continuing the story of the mysterious female spirit in the town of Chanderi.",

    "Gadar 2": "The sequel to the 2001 blockbuster Gadar, continuing the epic love story during the India-Pakistan partition era.",

    "Brahmastra: Part One - Shiva": "A fantasy adventure film about a young man who discovers his connection to a supernatural power called Brahmastra in an ancient world of Astras.",

    "KGF Chapter 2": "The continuation of Rocky's journey as he rises to become the ruler of the Kolar Gold Fields, facing powerful enemies.",

    "Sooryavanshi": "An action film featuring an Anti-Terrorism Squad officer who must thwart a terrorist attack on Mumbai.",

    "War": "An action thriller about an Indian soldier assigned to eliminate his former mentor who has gone rogue.",

    "Uri: The Surgical Strike": "Based on the 2016 Uri attack and India's surgical strikes in retaliation, showcasing the Indian Army's covert operation.",

    "Gully Boy": "Inspired by the lives of Indian street rappers, the film follows a young man from Mumbai's slums pursuing his dream of becoming a rapper.",

    "Andhadhun": "A black comedy thriller about a blind pianist who witnesses a murder, leading to a series of unexpected twists and turns.",

    "Article 15": "A crime drama addressing caste-based discrimination and violence in rural India, based on true events.",

    "Raazi": "A spy thriller based on the true story of an Indian intelligence agent who marries a Pakistani military officer to gather intelligence during the 1971 war.",

    "Tanhaji: The Unsung Warrior": "A historical action film depicting the life of Tanaji Malusare, a military leader in Chhatrapati Shivaji Maharaj's army.",

    "Chhichhore": "A comedy-drama about a group of friends from an engineering college who reunite years later to support a friend's suicidal son.",

    "Kabir Singh": "A romantic drama about a brilliant medical student whose life spirals into self-destruction after his girlfriend is forced to marry another man.",

    "Mission Mangal": "Based on India's Mars Orbiter Mission, showcasing the team of scientists who made the impossible possible on a shoestring budget.",

    "Super 30": "Based on the life of mathematician Anand Kumar who trains 30 underprivileged students for IIT entrance exams.",

    "Kesari": "Based on the Battle of Saragarhi where 21 Sikh soldiers fought against 10,000 Afghan invaders.",

    "Total Dhamaal": "A comedy adventure film about a group of people racing to find hidden treasure.",

    "Housefull 4": "A reincarnation comedy featuring three couples from the year 1419 who are reborn in 2019.",

    "Good Newwz": "A comedy about two couples with the same surname facing a sperm mix-up during IVF treatment.",

    "Shershaah": "A biographical war film based on the life of Param Vir Chakra awardee Captain Vikram Batra who laid down his life during the Kargil War.",

    "Gangubai Kathiawadi": "Based on the true story of Gangubai Harjivandas, who became a powerful figure in Mumbai's red-light district of Kamathipura.",

    "The Kashmir Files": "A film depicting the exodus of Kashmiri Hindus from Kashmir in the 1990s.",

    "Bhool Bhulaiyaa 2": "A horror-comedy sequel featuring a young man who pretends to be a fraud psychic but gets caught in a real supernatural mystery.",

    "Drishyam 2": "The sequel to Drishyam, continuing the story of Vijay Salgaonkar as he faces new challenges related to the crime he covered up.",

    "Rocky Aur Rani Kii Prem Kahaani": "A romantic comedy-drama about two contrasting individuals from different cultural backgrounds who fall in love.",

    "Kal Ho Naa Ho": "A romantic drama about a terminally ill man who helps two friends realize their love for each other.",

    "Kabhi Khushi Kabhie Gham": "An epic family drama about adoption, separation, and reunion in a wealthy Indian family.",

    "Dil Chahta Hai": "A coming-of-age film about three friends navigating love and life after college.",

    "Lagaan": "Set in British India, villagers accept a challenge to play cricket against the British to avoid paying oppressive taxes.",

    "Taare Zameen Par": "A drama about a dyslexic child whose life changes when an art teacher identifies his learning disability.",

    "Swades": "A NASA scientist returns to India and decides to stay back to bring electricity to a remote village.",

    "Rang De Basanti": "A film about a group of friends who are awakened to political corruption and injustice.",

    "Chak De! India": "A disgraced hockey player coaches the Indian women's national hockey team to championship glory.",

    "Barfi!": "A romantic comedy-drama about a deaf-mute boy and his relationships with two women, one of whom is autistic.",

    "Zindagi Na Milegi Dobara": "Three friends embark on a bachelor trip across Spain, confronting their fears and discovering themselves.",

    "Yeh Jawaani Hai Deewani": "A romantic drama about four friends on two separate trips, exploring themes of dreams, love, and friendship.",

    "Queen": "A young woman goes alone on her honeymoon to Paris and Amsterdam after her fiancé calls off the wedding.",

    "Highway": "A road trip film about a young woman who develops Stockholm syndrome after being kidnapped.",

    "Haider": "A modern-day adaptation of Shakespeare's Hamlet set in Kashmir during the insurgency.",

    "Kahaani": "A pregnant woman searches for her missing husband in Kolkata, uncovering a larger conspiracy.",

    "Piku": "A quirky comedy-drama about a father-daughter relationship centered around the father's constipation issues.",

    "Pink": "A courtroom drama addressing consent and women's rights in modern India.",

    "Toilet: Ek Prem Katha": "A social satire about a man's fight for his wife's dignity, campaigning for toilet construction in rural India.",

    "Badhaai Ho": "A comedy-drama about a middle-aged couple's unexpected pregnancy and their family's reaction to it.",

    "October": "A unique love story about a hotel management trainee caring for his comatose colleague.",

    "Udta Punjab": "A crime drama exposing the drug crisis in Punjab through interconnected stories.",

    "Masaan": "A poignant drama about four lives intersecting along the ghats of Varanasi, dealing with loss and redemption.",
}

def update_actor_bios():
    """Update actor biographies in MySQL database"""
    conn = mysql.connector.connect(
        host=os.getenv('MOVIEDB_HOST'),
        user=os.getenv('MOVIEDB_USER'),
        password=os.getenv('MOVIEDB_PASS'),
        database=os.getenv('MOVIEDB_NAME')
    )
    cur = conn.cursor()

    updated_count = 0
    for actor_name, bio in actor_bios.items():
        try:
            cur.execute("""
                UPDATE artists
                SET bio = %s
                WHERE name = %s
            """, (bio, actor_name))

            if cur.rowcount > 0:
                updated_count += 1
                print(f'[OK] Updated bio for {actor_name}')
            else:
                print(f'[SKIP] Actor not found: {actor_name}')
        except Exception as e:
            print(f'[ERROR] Failed to update {actor_name}: {str(e)}')

    conn.commit()
    cur.close()
    conn.close()

    print(f'\n[SUMMARY] Updated {updated_count} actor biographies')

def update_movie_descriptions():
    """Update movie descriptions in MongoDB"""
    client = MongoClient(os.getenv('MONGO_URI'))
    db = client['Bollywood']
    collection = db['movies']

    updated_count = 0
    inserted_count = 0

    for movie_title, description in movie_descriptions.items():
        try:
            # Check if movie exists
            existing = collection.find_one({'title': movie_title})

            if existing:
                # Update existing movie
                collection.update_one(
                    {'title': movie_title},
                    {'$set': {'short_description': description}}
                )
                updated_count += 1
                print(f'[OK] Updated description for {movie_title}')
            else:
                # Insert new movie
                collection.insert_one({
                    'title': movie_title,
                    'short_description': description
                })
                inserted_count += 1
                print(f'[NEW] Added {movie_title} to MongoDB')
        except Exception as e:
            print(f'[ERROR] Failed to process {movie_title}: {str(e)}')

    client.close()

    print(f'\n[SUMMARY] Updated {updated_count} movies, Inserted {inserted_count} new movies')

if __name__ == "__main__":
    print("=" * 60)
    print("UPDATING ACTOR BIOGRAPHIES")
    print("=" * 60)
    update_actor_bios()

    print("\n" + "=" * 60)
    print("UPDATING MOVIE DESCRIPTIONS")
    print("=" * 60)
    update_movie_descriptions()

    print("\n" + "=" * 60)
    print("ALL UPDATES COMPLETED!")
    print("=" * 60)
