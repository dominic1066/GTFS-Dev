use master
go

create database GTFSStaging
go

use GTFSStaging
go
CREATE TABLE gtfs_agency (
        agency_id NVARCHAR(100) NOT NULL PRIMARY KEY,
        city_id INT NOT NULL,
        agency_name NVARCHAR(255) NOT NULL,
        agency_url NVARCHAR(500) NOT NULL,
        agency_timezone NVARCHAR(100) NOT NULL,
        agency_lang NVARCHAR(10) NULL,
        agency_phone NVARCHAR(50) NULL,
        agency_fare_url NVARCHAR(500) NULL,
        agency_email NVARCHAR(255) NULL,
        created_date DATETIME2 DEFAULT GETDATE(),
        modified_date DATETIME2 DEFAULT GETDATE()
    );
CREATE TABLE gtfs_stops (
    stop_id NVARCHAR(100) NOT NULL PRIMARY KEY,
    city_id INT NOT NULL,
    stop_code NVARCHAR(50) NULL,
    stop_name NVARCHAR(255) NOT NULL,
    stop_desc NVARCHAR(500) NULL,
    stop_lat DECIMAL(10, 8) NOT NULL,
    stop_lon DECIMAL(11, 8) NOT NULL,
    zone_id NVARCHAR(100) NULL,
    stop_url NVARCHAR(500) NULL,
    location_type INT NULL DEFAULT 0,
    parent_station NVARCHAR(100) NULL,
    stop_timezone NVARCHAR(100) NULL,
    wheelchair_boarding INT NULL,
    level_id NVARCHAR(100) NULL,
    platform_code NVARCHAR(50) NULL,
    created_date DATETIME2 DEFAULT GETDATE(),
    modified_date DATETIME2 DEFAULT GETDATE()
);
CREATE TABLE gtfs_routes (
    route_id NVARCHAR(100) NOT NULL PRIMARY KEY,
    city_id INT NOT NULL,
    agency_id NVARCHAR(100) NULL,
    route_short_name NVARCHAR(50) NULL,
    route_long_name NVARCHAR(255) NULL,
    route_desc NVARCHAR(500) NULL,
    route_type INT NOT NULL,
    route_url NVARCHAR(500) NULL,
    route_color NVARCHAR(6) NULL,
    route_text_color NVARCHAR(6) NULL,
    route_sort_order INT NULL,
    continuous_pickup INT NULL,
    continuous_drop_off INT NULL,
    created_date DATETIME2 DEFAULT GETDATE(),
    modified_date DATETIME2 DEFAULT GETDATE()
);
CREATE TABLE gtfs_calendar (
    service_id NVARCHAR(100) NOT NULL PRIMARY KEY,
    city_id INT NOT NULL,
    monday BIT NOT NULL,
    tuesday BIT NOT NULL,
    wednesday BIT NOT NULL,
    thursday BIT NOT NULL,
    friday BIT NOT NULL,
    saturday BIT NOT NULL,
    sunday BIT NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    created_date DATETIME2 DEFAULT GETDATE(),
    modified_date DATETIME2 DEFAULT GETDATE()
);
CREATE TABLE gtfs_calendar_dates (
    service_id NVARCHAR(100) NOT NULL,
    city_id INT NOT NULL,
    date DATE NOT NULL,
    exception_type INT NOT NULL,
    created_date DATETIME2 DEFAULT GETDATE(),
    modified_date DATETIME2 DEFAULT GETDATE(),
    PRIMARY KEY (service_id, date)
);
CREATE TABLE gtfs_trips (
    trip_id NVARCHAR(100) NOT NULL PRIMARY KEY,
    city_id INT NOT NULL,
    route_id NVARCHAR(100) NOT NULL,
    service_id NVARCHAR(100) NOT NULL,
    trip_headsign NVARCHAR(255) NULL,
    trip_short_name NVARCHAR(100) NULL,
    direction_id INT NULL,
    block_id NVARCHAR(100) NULL,
    shape_id NVARCHAR(100) NULL,
    wheelchair_accessible INT NULL,
    bikes_allowed INT NULL,
    created_date DATETIME2 DEFAULT GETDATE(),
    modified_date DATETIME2 DEFAULT GETDATE()
);
CREATE TABLE gtfs_stop_times (
    trip_id NVARCHAR(100) NOT NULL,
    city_id INT NOT NULL,
    arrival_time INT NOT NULL,
    -- Seconds since midnight
    departure_time INT NOT NULL,
    -- Seconds since midnight
    stop_id NVARCHAR(100) NOT NULL,
    stop_sequence INT NOT NULL,
    stop_headsign NVARCHAR(255) NULL,
    pickup_type INT NULL DEFAULT 0,
    drop_off_type INT NULL DEFAULT 0,
    continuous_pickup INT NULL,
    continuous_drop_off INT NULL,
    shape_dist_traveled DECIMAL(10, 2) NULL,
    timepoint INT NULL,
    created_date DATETIME2 DEFAULT GETDATE(),
    modified_date DATETIME2 DEFAULT GETDATE(),
    PRIMARY KEY (trip_id, stop_sequence)
);
CREATE TABLE gtfs_shapes (
    shape_id NVARCHAR(100) NOT NULL,
    city_id INT NOT NULL,
    shape_pt_lat DECIMAL(10, 8) NOT NULL,
    shape_pt_lon DECIMAL(11, 8) NOT NULL,
    shape_pt_sequence INT NOT NULL,
    shape_dist_traveled DECIMAL(10, 2) NULL,
    created_date DATETIME2 DEFAULT GETDATE(),
    modified_date DATETIME2 DEFAULT GETDATE(),
    PRIMARY KEY (shape_id, shape_pt_sequence)
);
CREATE TABLE gtfs_transfers (
    from_stop_id NVARCHAR(100) NOT NULL,
    to_stop_id NVARCHAR(100) NOT NULL,
    city_id INT NOT NULL,
    transfer_type INT NOT NULL,
    min_transfer_time INT NULL,
    created_date DATETIME2 DEFAULT GETDATE(),
    modified_date DATETIME2 DEFAULT GETDATE(),
    PRIMARY KEY (from_stop_id, to_stop_id)
);
CREATE TABLE gtfs_feed_info (
    city_id INT NOT NULL PRIMARY KEY,
    feed_publisher_name NVARCHAR(255) NOT NULL,
    feed_publisher_url NVARCHAR(500) NOT NULL,
    feed_lang NVARCHAR(10) NOT NULL,
    default_lang NVARCHAR(10) NULL,
    feed_start_date DATE NULL,
    feed_end_date DATE NULL,
    feed_version NVARCHAR(100) NULL,
    feed_contact_email NVARCHAR(255) NULL,
    feed_contact_url NVARCHAR(500) NULL,
    created_date DATETIME2 DEFAULT GETDATE(),
    modified_date DATETIME2 DEFAULT GETDATE()
);

--EXEC(@SetupSQL);
PRINT ' Schema Created.';

-- 3. Loop through Cities and Load Data
DECLARE @CityID INT;
DECLARE @CityName NVARCHAR(255);
DECLARE @CRLFLineEnd bit;
DECLARE @DataPath NVARCHAR(256);
DECLARE @LoadSQL NVARCHAR(MAX);
declare @formatroot nvarchar(100);
set @formatroot = 'c:\GTFS\Formatfiles\';

DECLARE city_cursor CURSOR FOR 
SELECT Id, CityName FROM [10-66-Observations].dbo.TransitCity;

OPEN city_cursor;
FETCH NEXT FROM city_cursor INTO @CityID, @CityName;

WHILE @@FETCH_STATUS = 0 
BEGIN 
    select @CityID, @CityName
--    PRINT ' Loading data for City: ' + @CityName + ' (ID: ' + CAST(@CityID AS NVARCHAR) + ') ';
    SET @DataPath = 'C:\GTFS\' + @CityName + '\';
    print 'data path = ' + @DataPath
--    -- We use a TRY/CATCH block inside the dynamic SQL for each table to handle missing optional files
--    -- Note: OPENROWSET fails if file doesn' t exist.
----    SET @LoadSQL = 'USE ' + QUOTENAME(@NewDBName) + ';
 
--     -- gtfs_agency
     declare @filepath nvarchar(250)
     print @DataPath
     select @filepath = ''''
     print @filepath
     declare @sqlquery nvarchar(1000)
     declare @formatfile nvarchar(200)
     declare @errorfilepath nvarchar(200)

     BEGIN TRY
         select @filepath = '''' + @DataPath + 'agency.txt' + ''''
--         print @filepath
        set @formatfile = @formatroot + @cityName + '\agency.xml'
        set @errorfilepath = @formatroot + @cityname + '\agency_errors.txt'
         select @filepath, @formatfile
        set @sqlquery = 'INSERT INTO gtfs_agency (agency_id, city_id, agency_name, agency_url, agency_timezone, agency_lang, agency_phone, agency_fare_url)' +
            ' SELECT agency_id, ' + CAST(@CityID AS NVARCHAR) + ', agency_name, agency_url, agency_timezone, agency_lang, agency_phone, agency_fare_url' +
            ' FROM OPENROWSET(BULK ' + @filepath + ',  ' +
            '   FORMATFILE = ''' + @formatfile + ''', FIRSTROW=2) as d1';
--        select @sqlquery
--        print @sqlquery
        exec(@sqlquery)
        --WITH (agency_id NVARCHAR(100), agency_name NVARCHAR(255), agency_url NVARCHAR(500), agency_timezone NVARCHAR(100), agency_lang NVARCHAR(10), agency_phone NVARCHAR(50), agency_fare_url NVARCHAR(500), agency_email NVARCHAR(255)) 
        --AS d1;
        --;
     END TRY 
     BEGIN CATCH 
        PRINT 'agency.txt not found or error for ' + @CityName;
        print error_message()
     END CATCH

     -- gtfs_stops
     BEGIN TRY
        select @filepath = '''' + @DataPath + 'stops.txt' + ''''
        set @formatfile = @formatroot + @cityName + '\stops.xml'
        set @errorfilepath = @formatroot + @cityname + '\stop_errors.txt'
--         select @filepath, @formatfile
        set @sqlquery = 'INSERT INTO gtfs_stops (stop_id, city_id, stop_code, stop_name, stop_desc, stop_lat, stop_lon, zone_id, stop_url, location_type, parent_station, stop_timezone)' +
         ' SELECT stop_id, ' + CAST(@CityID AS NVARCHAR) + ', stop_code, stop_name, stop_desc, stop_lat, stop_lon, zone_id, stop_url, location_type, parent_station, stop_timezone ' +
            ' FROM OPENROWSET(BULK ' + @filepath + ',  ' +
            '   FORMATFILE = ''' + @formatfile + ''', FIRSTROW=2, maxerrors = 100, CODEPAGE = ''65001'', errorfile=''' + @errorfilepath + ''') as d2';
        print '--------------------------'
        exec(@sqlquery)
        print '--------------------------'
     END TRY 
     BEGIN CATCH 
        PRINT 'stops.txt not found or error for ' + @CityName; 
        print @sqlquery
        print error_message()
     END CATCH;
     select city_id, count(*) as stop_count from gtfs_stops group by city_id

 --SELECT stop_id, 1, stop_code, stop_name, stop_desc, stop_lat, stop_lon, zone_id, stop_url, location_type, parent_station, stop_timezone  FROM OPENROWSET(BULK 'C:\GTFS\Wellington\stops.txt',     FORMATFILE = 'c:\GTFS\Formatfiles\Wellington\stops.xml', FIRSTROW=2, maxerrors = 100, CODEPAGE = '65001', errorfile='c:\GTFS\Formatfiles\Wellington\stop_errors.txt') as d2
 --SELECT stop_id, 2, stop_code, stop_name, stop_desc, stop_lat, stop_lon, zone_id, stop_url, location_type, parent_station, stop_timezone  FROM OPENROWSET(BULK 'C:\GTFS\Auckland\stops.txt',     FORMATFILE = 'c:\GTFS\Formatfiles\Auckland\stops.xml', FIRSTROW=2, maxerrors = 100, CODEPAGE = '65001', errorfile='c:\GTFS\Formatfiles\Auckland\stop_errors.txt') as d2

--     go

--     select 'here'
 
 
     -- gtfs_routes
     BEGIN TRY
        set @filepath = '''' + @DataPath + 'routes.txt' + '''';
        set @formatfile = @formatroot + @cityName + '\routes.xml'
        set @errorfilepath = @formatroot + @cityname + '\route_errors.txt'
        set @sqlquery = 'INSERT INTO gtfs_routes (route_id, city_id, agency_id, route_short_name, route_long_name, route_desc, route_type, route_url, route_color, route_text_color, route_sort_order)' +
            ' SELECT route_id, ' + CAST(@CityID AS NVARCHAR) + ', agency_id, route_short_name, route_long_name, route_desc, route_type, route_url, route_color, route_text_color, route_sort_order' +
            ' FROM OPENROWSET(BULK ' + @filepath + ', ' +
            ' format=''CSV'',  FORMATFILE = ''' + @formatfile + ''', FIRSTROW=2, maxerrors = 100, CODEPAGE = ''65001'', errorfile=''' + @errorfilepath + ''') as d3';
         --WITH (route_id NVARCHAR(100), agency_id NVARCHAR(100), route_short_name NVARCHAR(50), route_long_name NVARCHAR(255), route_desc NVARCHAR(500), route_type INT, route_url NVARCHAR(500), route_color NVARCHAR(6), route_text_color NVARCHAR(6), route_sort_order INT, continuous_pickup INT, continuous_drop_off INT) AS Data;


        print '--------------------------'
        select @sqlquery as 'route query'
        exec(@sqlquery)
        --select count(*) as route_count from gtfs_routes
        print '--------------------------'
     END TRY 
     BEGIN CATCH 
        PRINT 'routes.txt not found or error for ' + @CityName; 
        print error_message()
     END CATCH;

     select city_id, count(*) as route_count from gtfs_routes group by city_id

 
     -- gtfs_calendar
     BEGIN TRY
         select @filepath = '''' + @DataPath + 'calendar.txt' + '''';
        set @formatfile = @formatroot + @cityName + '\calendar.xml'
        set @errorfilepath = @formatroot + @cityname + '\calendar_errors.txt'
        set @sqlquery = 'INSERT INTO gtfs_calendar (service_id, city_id, monday, tuesday, wednesday, thursday, friday, saturday, sunday, start_date, end_date)' +
            ' SELECT service_id, ' + CAST(@CityID AS NVARCHAR) + ', monday, tuesday, wednesday, thursday, friday, saturday, sunday, start_date, end_date' +
            ' FROM OPENROWSET(BULK ' + @filepath + ', '+
            ' FORMATFILE=''' + @formatfile + ''', FIRSTROW=2, maxerrors = 100, CODEPAGE = ''65001'', errorfile=''' + @errorfilepath + ''') as d4';
        --WITH (service_id NVARCHAR(100), monday BIT, tuesday BIT, wednesday BIT, thursday BIT, friday BIT, saturday BIT, sunday BIT, start_date DATE, end_date DATE) AS Data;
        print '--------------------------'
        select @sqlquery as 'calendar query'
        exec(@sqlquery)
        select count(*) as calendar_count from gtfs_calendar
        print '--------------------------'
     END TRY 
     BEGIN CATCH 
        PRINT 'calendar.txt not found or error for ' + @CityName; 
        print error_message()
     END CATCH;

     select city_id, count(*) as calendar_count from gtfs_calendar group by city_id

 
     -- gtfs_calendar_dates
     BEGIN TRY
        set @filepath = '''' + @DataPath + 'calendar_dates.txt' + '''';
        set @formatfile = @formatroot + @cityName + '\calendar_dates.xml'
        set @errorfilepath = @formatroot + @cityname + '\calendar__dates_errors.txt'
        set @sqlquery = 'INSERT INTO gtfs_calendar_dates (service_id, city_id, date, exception_type)' +
            ' SELECT service_id, ' + CAST(@CityID AS NVARCHAR) + ', date, exception_type' +
            ' FROM OPENROWSET(BULK ' + @filepath + ', '+
            ' FORMATFILE=''' + @formatfile + ''', FIRSTROW=2, maxerrors = 100, CODEPAGE = ''65001'', errorfile=''' + @errorfilepath + ''') as d5';
        select @sqlquery as 'calendar query'
        exec(@sqlquery)
     END TRY 
     BEGIN CATCH 
        PRINT 'calendar_dates.txt not found or error for ' + @CityName; 
        print error_message()
     END CATCH;

     select city_id, count(*) as calendar_date_count from gtfs_calendar_dates group by city_id

 
     -- gtfs_shapes
     BEGIN TRY
        set @filepath = '''' + @DataPath + 'shapes.txt' + '''';
        set @formatfile = @formatroot + @cityName + '\shapes.xml'
        set @errorfilepath = @formatroot + @cityname + '\shapes_errors.txt'
        set @sqlquery = 'INSERT INTO gtfs_shapes (shape_id, city_id, shape_pt_lat, shape_pt_lon, shape_pt_sequence, shape_dist_traveled)' +
            ' SELECT shape_id, ' + CAST(@CityID AS NVARCHAR) + ', shape_pt_lat, shape_pt_lon, shape_pt_sequence, shape_dist_traveled' +
            ' FROM OPENROWSET(BULK ' + @filepath + ',' +
            ' FORMATFILE=''' + @formatfile + ''', FIRSTROW=2, maxerrors = 100, CODEPAGE = ''65001'', errorfile=''' + @errorfilepath + ''') as d6';
        select @sqlquery as 'shapes query'
        exec(@sqlquery)
     END TRY 
     BEGIN CATCH 
        PRINT 'shapes.txt not found or error for ' + @CityName; 
        print error_message()
     END CATCH;

     select city_id, count(*) from gtfs_shapes group by city_id

 
     -- gtfs_trips
     BEGIN TRY
        set @filepath = '''' + @DataPath + 'trips.txt' + '''';
        set @formatfile = @formatroot + @cityName + '\trips.xml'
        set @errorfilepath = @formatroot + @cityname + '\trips_errors.txt'
        set @sqlquery = 'INSERT INTO gtfs_trips (trip_id, city_id, route_id, service_id, trip_headsign, direction_id, block_id, shape_id, wheelchair_accessible, bikes_allowed)' +
            ' SELECT trip_id, ' + CAST(@CityID AS NVARCHAR) + ', route_id, service_id, trip_headsign, direction_id, block_id, shape_id, wheelchair_accessible, bikes_allowed' +
            ' FROM OPENROWSET(BULK ' + @filepath + ', ' +
            ' FORMAT = ''CSV'', FORMATFILE=''' + @formatfile + ''', FIRSTROW=2, maxerrors = 100, CODEPAGE = ''65001'', errorfile=''' + @errorfilepath + ''') as d7';
        select @sqlquery as trips_query
        exec(@sqlquery)
     END TRY 
     BEGIN CATCH 
        PRINT 'trips.txt not found or error for ' + @CityName;
        print error_message()
        END CATCH;

    select city_id, count(*) as trips_count from gtfs_trips group by city_id


 
     -- gtfs_stop_times (With Time Conversion)
     BEGIN TRY
        set @filepath = '''' + @DataPath + 'stop_times.txt' + '''';
        set @formatfile = @formatroot + @cityName + '\stop_times.xml'
        set @errorfilepath = @formatroot + @cityname + '\stop_times_errors.txt'
        set @sqlquery = 'INSERT INTO gtfs_stop_times ('+
            ' trip_id, city_id, arrival_time, departure_time, stop_id, stop_sequence, ' +
            ' stop_headsign, pickup_type, drop_off_type, shape_dist_traveled, timepoint ) ' +
            ' SELECT trip_id, ' + CAST(@CityID AS NVARCHAR) + ', ' +
            ' (CAST(PARSENAME(REPLACE(arrival_time, '':'', ''.''), 3) AS INT) * 3600 + CAST(PARSENAME(REPLACE(arrival_time, '':'', ''.''), 2) AS INT) * 60 + ' +
            '  CAST(PARSENAME(REPLACE(arrival_time, '':'', ''.''), 1) AS INT)), ' + 
            ' (CAST(PARSENAME(REPLACE(departure_time, '':'', ''.''), 3) AS INT) * 3600 + CAST(PARSENAME(REPLACE(departure_time, '':'', ''.''), 2) AS INT) * 60 + ' +
            '  CAST(PARSENAME(REPLACE(departure_time, '':'', ''.''), 1) AS INT)), ' +
            ' stop_id, stop_sequence, stop_headsign, pickup_type, drop_off_type, shape_dist_traveled, timepoint' +
            ' FROM OPENROWSET(BULK ' + @filepath + ', FORMAT=''CSV'', ' +
            ' FORMATFILE=''' + @formatfile + ''', FIRSTROW=2, maxerrors = 100, CODEPAGE = ''65001'', errorfile=''' + @errorfilepath + ''') as d8';
        select @sqlquery as stop_times_query
        exec(@sqlquery)
    END TRY 
    BEGIN CATCH 
        PRINT 'stop_times.txt not found or error for ' + @CityName; 
        print error_message()
    END CATCH;

    select city_id, count(*) as stop_times_count from gtfs_stop_times group by city_id


    -- Not gonna bother with transfers. At this stage they are irrelevant to what I'm doing
    -- and the Wellington extensions to the schema break the primary key.
     -- gtfs_transfers
     --BEGIN TRY
     --   set @filepath = '''' + @DataPath + 'transfers.txt' + '''';
     --   set @formatfile = @formatroot + @cityName + '\transfers.xml'
     --   set @errorfilepath = @formatroot + @cityname + '\transfers_errors.txt'
     --   set @sqlquery = 'INSERT INTO gtfs_transfers (from_stop_id, to_stop_id, city_id, transfer_type, min_transfer_time) ' +
     --       ' SELECT from_stop_id, to_stop_id, ' + CAST(@CityID AS NVARCHAR) + ', transfer_type, min_transfer_time ' +
     --       '    FROM OPENROWSET(BULK ' + @filepath + ', FORMAT=''CSV'', ' +
     --       ' FORMATFILE=''' + @formatfile + ''', FIRSTROW=2, maxerrors = 100, CODEPAGE = ''65001'', errorfile=''' + @errorfilepath + ''') as d9';
     --   select @sqlquery as transfers_query
     --   exec(@sqlquery)
     --END TRY 
     --BEGIN CATCH 
     --   PRINT 'transfers.txt not found or error for ' + @CityName; 
     --   print error_message()
     --END CATCH;

     --select city_id, count(*) as transfers_count from gtfs_transfers group by city_id

     FETCH NEXT FROM city_cursor INTO @CityID, @CityName;
end

deallocate city_cursor
 

go
use master
go
 

 --INSERT INTO gtfs_routes (route_id, city_id, agency_id, route_short_name, route_long_name, route_desc, route_type, route_url, route_color, route_text_color, route_sort_order, continuous_pickup, continuous_drop_off) 
 --SELECT route_id, 1, agency_id, route_short_name, route_long_name, route_desc, route_type, route_url, route_color, route_text_color, route_sort_order 
 --   FROM OPENROWSET(BULK 'C:\GTFS\Wellington\routes.txt',    
 --       FORMATFILE = 'c:\GTFS\Formatfiles\Wellington\routes.xml', 
 --       FIRSTROW=2, 
 --       maxerrors = 100, 
 --       CODEPAGE = '65001',
 --       format='CSV',
 --       errorfile='c:\GTFS\Formatfiles\Wellington\route_errors.txt') as d3
 -- 4. Swap Logic (Commented out for safety, user can uncomment)
 
 DECLARE @CurrentDB NVARCHAR(128) = ' GTFS_Live ';
 DECLARE @OldDB NVARCHAR(128) = ' GTFS_Old ';
 
 IF DB_ID(@CurrentDB) IS NOT NULL
 BEGIN
     print 'renaming old database'
     ALTER DATABASE [GTFS_Live] SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
     ALTER DATABASE [GTFS_Live] MODIFY NAME = [GTFS_Old];
     ALTER DATABASE [GTFS_Old] SET MULTI_USER;
 END
 
 DECLARE @StagingDBActual NVARCHAR(128) = 'GTFSStaging';
 DECLARE @RenameSQL NVARCHAR(MAX);
 SET @RenameSQL = ' ALTER DATABASE ' + QUOTENAME(@StagingDBActual) + '
SET SINGLE_USER WITH ROLLBACK IMMEDIATE;
' +
 ' ALTER DATABASE ' + QUOTENAME(@StagingDBActual) + '
MODIFY NAME = [GTFS_Live];
' +
 ' ALTER DATABASE [GTFS_Live]
SET MULTI_USER;
';
 EXEC(@RenameSQL);


