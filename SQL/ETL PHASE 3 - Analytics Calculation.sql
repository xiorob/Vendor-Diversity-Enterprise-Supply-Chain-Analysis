USE SpotifyProducer2;
GO

-- Query view to rank producer listener analytics
CREATE OR ALTER VIEW dbo.vw_ProducerDependencyIndex AS
WITH TotalScrobbles AS (
    SELECT COUNT(*) AS GrandTotalPlays FROM dbo.StreamingLogs) --calculates total play cound for all logs
SELECT
    p.ProducerName,
    COUNT(l.LogID) AS TotalScrobbles, --times listened to song with a certain producer
    COUNT(DISTINCT s.SongID) AS UniqueSongsProduced, --unique tracks with the certain producer
    CAST(ROUND((COUNT(l.LogID) * 100.0) / t.GrandTotalPlays, 2) AS decimal(5,2)) AS PercentOfTotalListening, --calculates the producer scrobbles/grand total scrobbles and multiply by 100
    DENSE_RANK() OVER (ORDER BY COUNT(l.LogID) DESC) AS DependencyRank
FROM dbo.Producers p
INNER JOIN dbo.SongProducers sp 
    ON p.ProducerID = sp.ProducerID
INNER JOIN dbo.Songs s 
    ON sp.SongID = s.SongID
INNER JOIN dbo.StreamingLogs l 
    ON s.SongID = l.SongID
CROSS JOIN TotalScrobbles t
GROUP BY p.ProducerID, p.ProducerName, t.GrandTotalPlays;
GO
