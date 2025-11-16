/**
Combien y'a t-il d'aéroports en tout, de départ et de destination ?
**/

-- Nombre total d'aéroports
SELECT COUNT(*) AS total_airports FROM airports;

-- Nombre d'aéroports de départ
SELECT COUNT(DISTINCT origin) AS departure_airports FROM flights;

-- Nombre d'aéroports de destination
SELECT COUNT(DISTINCT dest) AS destination_airports FROM flights;

/**
Combien y-a-t-il d'aéroports où on ne passe pas à l'heure d'été ? de fuseaux horaires ?
**/

-- Nombre d'aéroports sans heure d'été (dst = 'N')
SELECT COUNT(*) AS airports_no_dst
FROM airports
WHERE dst = 'N';

-- Nombre de fuseaux horaires différents
SELECT COUNT(DISTINCT tz) AS timezone_count FROM airports;

/**
Combien y'a t-il de compagnies, d'avions, de vols annulés ?
**/

-- Nombre de compagnies
SELECT COUNT(*) AS airline_count FROM airlines;

-- Nombre d'avions
SELECT COUNT(*) AS plane_count FROM planes;

-- Nombre de vols annulés (vols sans heure de départ ni d'arrivée)
SELECT COUNT(*) AS cancelled_flights
FROM flights
WHERE dep_time IS NULL AND arr_time IS NULL;

/**
Quel est l'aéroport de départ le plus emprunté ?

Quelles sont les 10 destinations les plus (moins) prisées (en indiquant le nom complet des destinations et non juste le code correspondant et le % corresp pour chaque destination) ?

Quelle sont les 10 avions qui ont le plus (moins) décollé ?
**/

-- Aéroport de départ le plus emprunté
SELECT
    f.origin,
    a.name AS airport_name,
    COUNT(*) AS flight_count
FROM flights f
JOIN airports a ON f.origin = a.faa
GROUP BY f.origin, a.name
ORDER BY flight_count DESC
LIMIT 1;

-- Top 10 destinations les plus prisées (avec nom et pourcentage)
SELECT
    f.dest,
    a.name AS destination_name,
    COUNT(*) AS flight_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM flights), 2) AS percentage
FROM flights f
JOIN airports a ON f.dest = a.faa
GROUP BY f.dest, a.name
ORDER BY flight_count DESC
LIMIT 10;

-- Top 10 destinations les moins prisées (avec nom et pourcentage)
SELECT
    f.dest,
    a.name AS destination_name,
    COUNT(*) AS flight_count,
    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM flights), 2) AS percentage
FROM flights f
JOIN airports a ON f.dest = a.faa
GROUP BY f.dest, a.name
ORDER BY flight_count ASC
LIMIT 10;

-- Top 10 avions qui ont le plus décollé
SELECT
    tailnum,
    COUNT(*) AS flight_count
FROM flights
WHERE tailnum IS NOT NULL
GROUP BY tailnum
ORDER BY flight_count DESC
LIMIT 10;

-- Top 10 avions qui ont le moins décollé
SELECT
    tailnum,
    COUNT(*) AS flight_count
FROM flights
WHERE tailnum IS NOT NULL
GROUP BY tailnum
ORDER BY flight_count ASC
LIMIT 10;

/**
Combien chaque compagnie a desservi de destination ?

Combien chaque compagnie a desservie de destination par aéroport d'origine. Réaliser les graphiques adéquats qui synthétisent ces informations ?
**/

-- Nombre de destinations par compagnie
SELECT
    f.carrier,
    al.name AS airline_name,
    COUNT(DISTINCT f.dest) AS destination_count
FROM flights f
JOIN airlines al ON f.carrier = al.carrier
GROUP BY f.carrier, al.name
ORDER BY destination_count DESC;

-- Nombre de destinations par compagnie et par aéroport d'origine
SELECT
    f.carrier,
    al.name AS airline_name,
    f.origin,
    ao.name AS origin_name,
    COUNT(DISTINCT f.dest) AS destination_count
FROM flights f
JOIN airlines al ON f.carrier = al.carrier
JOIN airports ao ON f.origin = ao.faa
GROUP BY f.carrier, al.name, f.origin, ao.name
ORDER BY f.carrier, f.origin;

/**
Trouver tous les vols ayant atterri à Houston (IAH ou HOU) ?

Combien de vols partent de NYC airports vers Seattle, combien de compagnies desservent cette destination et combien d'avions "uniques" ?
**/

-- Vols ayant atterri à Houston (IAH ou HOU)
SELECT *
FROM flights
WHERE dest IN ('IAH', 'HOU');

-- Statistiques des vols de NYC vers Seattle
SELECT
    COUNT(*) AS total_flights,
    COUNT(DISTINCT carrier) AS airline_count,
    COUNT(DISTINCT tailnum) AS unique_planes
FROM flights
WHERE origin IN ('JFK', 'LGA', 'EWR')
  AND dest = 'SEA';

/**
Trouver le nombre de vols par destination ? Trier les vols suivant la destination, l'aéroport d'origine, la compagnie dans un ordre alphabétique croissant (en réalisant les jointures nécessaires pour obtenir les noms explicites des aéroports) ?
**/

-- Nombre de vols par destination
SELECT
    dest,
    COUNT(*) AS flight_count
FROM flights
GROUP BY dest
ORDER BY flight_count DESC;

-- Vols triés par destination, origine, compagnie (avec noms explicites)
SELECT
    ad.name AS destination_name,
    ao.name AS origin_name,
    al.name AS airline_name,
    COUNT(*) AS flight_count
FROM flights f
JOIN airports ad ON f.dest = ad.faa
JOIN airports ao ON f.origin = ao.faa
JOIN airlines al ON f.carrier = al.carrier
GROUP BY ad.name, ao.name, al.name
ORDER BY ad.name ASC, ao.name ASC, al.name ASC;

/**
Quelles sont les compagnies qui n'opèrent pas sur tous les aéroports d'origine ? Quelles sont les compagnies qui desservent l'ensemble de destinations ?
Faire un tableau où l'on récupère l'ensemble des origines et des destinations pour l'ensemble des compagnies.
**/

-- Compagnies qui n'opèrent pas sur tous les aéroports d'origine
SELECT
    al.carrier,
    al.name,
    COUNT(DISTINCT f.origin) AS origin_count,
    (SELECT COUNT(DISTINCT origin) FROM flights) AS total_origins
FROM airlines al
LEFT JOIN flights f ON al.carrier = f.carrier
GROUP BY al.carrier, al.name
HAVING COUNT(DISTINCT f.origin) < (SELECT COUNT(DISTINCT origin) FROM flights);

-- Compagnies qui desservent toutes les destinations (peut ne rien retourner)
SELECT
    al.carrier,
    al.name,
    COUNT(DISTINCT f.dest) AS dest_count,
    (SELECT COUNT(DISTINCT dest) FROM flights) AS total_destinations
FROM airlines al
LEFT JOIN flights f ON al.carrier = f.carrier
GROUP BY al.carrier, al.name
HAVING COUNT(DISTINCT f.dest) = (SELECT COUNT(DISTINCT dest) FROM flights);

-- Alternative : Top compagnies par couverture de destinations (%)
SELECT
    al.carrier,
    al.name,
    COUNT(DISTINCT f.dest) AS dest_count,
    (SELECT COUNT(DISTINCT dest) FROM flights) AS total_destinations,
    ROUND(COUNT(DISTINCT f.dest) * 100.0 / (SELECT COUNT(DISTINCT dest) FROM flights), 2) AS coverage_percentage
FROM airlines al
LEFT JOIN flights f ON al.carrier = f.carrier
GROUP BY al.carrier, al.name
ORDER BY dest_count DESC;

-- Tableau des origines et destinations par compagnie
SELECT
    al.name AS airline_name,
    STRING_AGG(DISTINCT f.origin, ', ' ORDER BY f.origin) AS origins,
    STRING_AGG(DISTINCT f.dest, ', ' ORDER BY f.dest) AS destinations
FROM airlines al
LEFT JOIN flights f ON al.carrier = f.carrier
GROUP BY al.name;

/**
Quelles sont les destinations qui sont exclusives à certaines compagnies ?
**/

-- Destinations exclusives à une seule compagnie
SELECT
    f.dest,
    a.name AS destination_name,
    f.carrier,
    al.name AS airline_name,
    COUNT(*) AS flight_count
FROM flights f
JOIN airports a ON f.dest = a.faa
JOIN airlines al ON f.carrier = al.carrier
WHERE f.dest IN (
    SELECT dest
    FROM flights
    GROUP BY dest
    HAVING COUNT(DISTINCT carrier) = 1
)
GROUP BY f.dest, a.name, f.carrier, al.name
ORDER BY flight_count DESC;

/**
Filtrer le vol pour trouver ceux exploités par United, American ou Delta ?
**/

-- Vols exploités par United, American ou Delta
SELECT f.*
FROM flights f
JOIN airlines al ON f.carrier = al.carrier
WHERE al.name IN ('United Air Lines Inc.', 'American Airlines Inc.', 'Delta Air Lines Inc.')
ORDER BY f.year, f.month, f.day, f.hour, f.minute;
