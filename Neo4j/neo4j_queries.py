from neo4j import GraphDatabase

URI = "neo4j://localhost:7687"
AUTH = ("neo4j", "pass")

# a. List all people
def get_all_people(driver):
    query = "MATCH (p:Person) RETURN p.name AS PersonName"
    with driver.session() as session:
        result = session.run(query)
        print("\na. List all people")
        for record in result:
            print(f"- {record['PersonName']}")

# b. Find all friends of Alice
def get_alices_friends(driver):
    query = """
    MATCH (a:Person {name: 'Alice'})-[:FRIENDS_WITH]-(friend:Person) 
    RETURN friend.name AS AlicesFriends
    """
    with driver.session() as session:
        result = session.run(query)
        print("\nb. Friends of Alice")
        for record in result:
            print(f"- {record['AlicesFriends']}")

# c. Find all people living in Paris
def get_people_in_paris(driver):
    query = "MATCH (p:Person {city: 'Paris'}) RETURN p.name AS PeopleInParis"
    with driver.session() as session:
        result = session.run(query)
        print("\nc. People living in Paris")
        for record in result:
            print(f"- {record['PeopleInParis']}")

# d. Find all friendship pairs (name1, name2) with the year they became friends
def get_friendship_pairs(driver):
    query = """
    MATCH (p1:Person)-[r:FRIENDS_WITH]->(p2:Person) 
    RETURN p1.name AS name1, p2.name AS name2, r.since AS year
    """
    with driver.session() as session:
        result = session.run(query)
        print("\nd. Friendship Pairs and Year")
        for record in result:
            print(f"- {record['name1']} & {record['name2']} (Since: {record['year']})")

# e. Count number of friends each person has
def count_friends(driver):
    query = """
    MATCH (p:Person)-[:FRIENDS_WITH]-(friend:Person) 
    RETURN p.name AS person, count(friend) AS numberOfFriends
    """
    with driver.session() as session:
        result = session.run(query)
        print("\ne. Number of friends per person")
        for record in result:
            print(f"- {record['person']}: {record['numberOfFriends']} friend(s)")

# f. Find all people who like Cooking 
def get_people_who_like_cooking(driver):
    query = """
    MATCH (p:Person)-[:LIKES]->(:Hobby {name: 'Cooking'}) 
    RETURN p.name AS Chefs
    """
    with driver.session() as session:
        result = session.run(query)
        print("\nf. People who like Cooking")
        for record in result:
            print(f"- {record['Chefs']}")

# g. Find friends who share at least one hobby
def get_friends_with_shared_hobbies(driver):
    query = """
    MATCH (p1:Person)-[:FRIENDS_WITH]-(p2:Person)
    MATCH (p1)-[:LIKES]->(h:Hobby)<-[:LIKES]-(p2)
    RETURN p1.name AS Friend1, p2.name AS Friend2, h.name AS SharedHobby
    """
    with driver.session() as session:
        result = session.run(query)
        print("\ng. Friends sharing a hobby")
        for record in result:
            print(f"- {record['Friend1']} & {record['Friend2']} share: {record['SharedHobby']}")

# h. Count hobbies by city
def count_hobbies_by_city(driver):
    query = """
    MATCH (p:Person)-[:LIKES]->(h:Hobby) 
    RETURN p.city AS city, count(DISTINCT h) AS TotalHobbies
    """
    with driver.session() as session:
        result = session.run(query)
        print("\nh. Hobbies count by city")
        for record in result:
            print(f"- {record['city']}: {record['TotalHobbies']} unique hobbies")

# i. Most popular hobby
def get_most_popular_hobby(driver):
    query = """
    MATCH (p:Person)-[:LIKES]->(h:Hobby) 
    RETURN h.name AS Hobby, count(p) AS Popularity 
    ORDER BY Popularity DESC 
    LIMIT 1
    """
    with driver.session() as session:
        result = session.run(query)
        print("\ni. Most popular hobby")
        for record in result:
            print(f"- '{record['Hobby']}' with {record['Popularity']} likes")


if __name__ == "__main__":
    try:
        with GraphDatabase.driver(URI, auth=AUTH) as driver:
            get_all_people(driver)
            get_alices_friends(driver)
            get_people_in_paris(driver)
            get_friendship_pairs(driver)
            count_friends(driver)
            get_people_who_like_cooking(driver)
            get_friends_with_shared_hobbies(driver)
            count_hobbies_by_city(driver)
            get_most_popular_hobby(driver)
    except Exception as e:
        print(f"Σφάλμα: {e}")                                                