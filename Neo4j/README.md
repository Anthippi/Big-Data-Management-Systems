# Project #3 - Graph Databases / Neo4j
**Big Data Management Systems**
>**Ανθίππη Φατσέα 3190209**

## Introduction and Setup
This project involves designing a Neo4j graph database to model a social network of users and their hobbies. The database is constructed by importing four datasets: `people.csv`, `friendships.csv`, `hobbies.csv`, and `likes.csv`. I executed various operations including data modeling, graph population using the Neo4j environment, and executing complex Cypher queries **programmatically via a Python script using the official Neo4j driver**.

## Environment
* **Database:** Neo4j Desktop
* **Query Language:** Cypher
* **Programming Language:** Python (`neo4j` library)

## Database Architecture and Operations

### Database Architecture
The graph database schema consists of two main Node Labels and two Relationship Types:

**Nodes:**
* **Person:** Represents individuals in the network (Properties: id, name, age, city).
<div align="center">
<img src="photos/person.png" width= "300">
</div>

* **Hobby:** Represents various activities or interests (Properties: hobby_id, name).
<div align="center">
<img src="photos/hobby.png" width="400">
</div>

**Relationships:**
* **FRIENDS_WITH:** Connects two `Person` nodes. Includes a `since` property to denote the year the friendship started.
<div align="center">
<img src="photos/friends.png" width="400">
</div>

* **LIKES:** Connects a `Person` node to a `Hobby` node, indicating their specific interests.
<div align="center">
<img src="photos/likes.png" width="400">
</div>

**Graph**
Bellow is the full graph showing all `Nodes` and their corresponding `Relationships` : 
<div align="center">
<img src="photos/connections.png" width="108">
<img src="photos/graphs.png" width="400">
</div>

### Operations
The database was populated using the built-in Neo4j Data Importer. After mapping the nodes and defining their relationships (foreign keys to directed graph edges), the data was seamlessly ingested to form the interconnected social network graph. 

Following the ingestion, a local connection to the database (`neo4j://localhost:7687`) was established using Python. All subsequent graph traversals and aggregations were executed by passing Cypher statements through the Python driver.

## Queries

### **(a) List all people**
This query retrieves the names of all individuals present in the graph.

```sql
MATCH (p:Person)
RETURN p.name AS PersonName;
```

**Output**

```
Alice
Bob
Charlie
David
Eva
```

### **(b) Find all friends of Alice**
Locates all nodes connected to ``Alice`` via the ``FRIENDS_WITH`` relationship.

```sql
MATCH (a:Person {name: 'Alice'})-[:FRIENDS_WITH]-(friend:Person) 
RETURN friend.name AS AlicesFriends;
```

**Output**

```
Bob
Charlie
```

### **(c) Find all people living in Paris**
Filters the ``Person`` nodes based on their ``city`` property.

```sql
MATCH (p:Person {city: 'Paris'}) 
RETURN p.name AS PeopleInParis;
```

**Output**

```
Charlie
Eva
```

### **(d) Find all friendship pairs with the year they became friends**
Retrieves pairs of friends and the ``since`` property from their relationship edge.

```sql
MATCH (p1:Person)-[r:FRIENDS_WITH]->(p2:Person) 
RETURN p1.name AS name1, p2.name AS name2, r.since AS year;
```

**Output**

```
Alice & Bob (Since: 2018)
Alice & Charlie (Since: 2019)
Bob & David (Since: 2017)
Charlie & Eva (Since: 2020)
```

### **(e) Count number of friends each person has**
Groups by person and counts the number of ``FRIENDS_WITH`` relationships they have.

```sql
MATCH (p:Person)-[:FRIENDS_WITH]-(friend:Person) 
RETURN p.name AS person, count(friend) AS numberOfFriends;
```
**Output**

```
Alice: 2 friend(s)
Bob: 2 friend(s)
Charlie: 2 friend(s)
David: 1 friend(s)
Eva: 1 friend(s)
```

### **(f) Find all people who like Cooking** 
Finds all ``Person`` nodes that have a ``LIKES`` relationship pointing to the 'Cooking' hobby node.

```sql
MATCH (p:Person)-[:LIKES]->(:Hobby {name: 'Cooking'}) 
RETURN p.name AS Chefs;
```
**Output**

```
Charlie
Eva
```

### **(g) Find friends who share at least one hobby**
Combines the ``FRIENDS_WITH`` and ``LIKES`` relationships to find connected friends who also point to the exact same ``Hobby`` node.

```sql
MATCH (p1:Person)-[:FRIENDS_WITH]-(p2:Person)
MATCH (p1)-[:LIKES]->(h:Hobby)<-[:LIKES]-(p2)
RETURN p1.name AS Friend1, p2.name AS Friend2, h.name AS SharedHobby;
```
**Output**

```
Charlie & Alice share: Reading
Alice & Charlie share: Reading
Eva & Charlie share: Cooking
Charlie & Eva share: Cooking
```

### **(h) Count hobbies by city** 
Groups the population by city and counts the unique hobbies associated with those residents.
```sql
MATCH (p:Person)-[:LIKES]->(h:Hobby) 
RETURN p.city AS city, count(DISTINCT h) AS TotalHobbies;
```
**Output**

```
London: 3 unique hobbies
Paris: 2 unique hobbies
New York: 1 unique hobbies
```

### **(i) Most popular hobby** 
Aggregates the total number of incoming ``LIKES`` for each hobby, sorts them in descending order, and returns the top result.

```sql 
MATCH (p:Person)-[:LIKES]->(h:Hobby) 
RETURN h.name AS Hobby, count(p) AS Popularity 
ORDER BY Popularity DESC 
LIMIT 1;
```
**Output**

```
'Reading' with 2 likes
```
