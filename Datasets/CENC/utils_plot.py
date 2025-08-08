import time
import json
import math
import pandas as pd
import numpy as np
import urllib.request
import requests
import tarfile
import shutil
import re
import os
import zipfile
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
from dateutil.relativedelta import relativedelta
from scipy.ndimage import uniform_filter1d
import geopandas as gpd
import cartopy.crs as ccrs
from shapely.geometry import Point
from shapely.geometry.polygon import Polygon



# # Dataset Section
def download_USGS_data(start_year, start_month,end_year,end_month, max_lat, min_lat, max_lon, min_lon, minimum_magnitude):
	start_time = datetime(start_year,start_month,1)
	end_time = datetime(end_year,end_month,1)
	url = (
		"https://earthquake.usgs.gov/fdsnws/event/1/query.csv?"
		f"starttime={start_time.strftime('%Y-%m-%dT%H:%M:%S')}&endtime={end_time.strftime('%Y-%m-%dT%H:%M:%S')}"
		f"&maxlatitude={max_lat}&minlatitude={min_lat}&maxlongitude={max_lon}"
		f"&minlongitude={min_lon}&minmagnitude={minimum_magnitude}&eventtype=earthquake&orderby=time-asc"
	)

	filename = f"USGS_catalog/{start_time.strftime('%Y%m%d')}_{end_time.strftime('%Y%m%d')}.csv"
	os.makedirs("USGS_catalog", exist_ok=True)
	urllib.request.urlretrieve(url, filename)
	return filename



def download_China_data_CENC(start_year, start_month,start_day,end_year, end_month,end_day,max_lat, min_lat, max_lon, min_lon,minimum_magnitude):
	start_time = datetime(start_year,start_month,start_day) 
	end_time = datetime(end_year,end_month,end_day)
	
	times = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
	timeArray = time.strptime(times, '%Y-%m-%d %H:%M:%S')
	timeStamp= int(time.mktime(timeArray))
	time.sleep(5)
	
	url = (
		"https://www.ceic.ac.cn/ajax/search?"
		f"page=1&&start={start_time.strftime('%Y-%m-%d %H:%M:%S')}&&end={end_time.strftime('%Y-%m-%d %H:%M:%S')}"
		f"&&jingdu1={min_lon}&&jingdu2={max_lon}&&weidu1={min_lat}&&weidu2={max_lat}&&height1=&&height2="
		f"&&zhenji1={minimum_magnitude}&&zhenji2=&&callback=jQuery180017662835951203926_1727276133223&_={timeStamp}"
	)
	
	#r equest 
	response = requests.get(url, verify=False) 
	
	#encoding and decoding
	encoding=cchardet.detect(response.content)['encoding']
	html=response.content.decode(encoding)
	
	# Remove the prefix from the returned jQuery callback function, as this part cannot be decoded.
	json_data = re.sub(r'jQuery\d+_\d+\(', '', html)  
	json_data = json_data[:-1]  # remove the last bracket

    #obtain the total page
	total_pages = int(json_data.rsplit(':', 1)[-1].rstrip('}'))
	print("pages is :", total_pages)
	
	# numerate for all pages
	filenames = []
	for page in range(1, total_pages + 1):
		url = (
			f"https://www.ceic.ac.cn/ajax/search?"
			f"page={page}&&start={start_time.strftime('%Y-%m-%d %H:%M:%S')}&&end={end_time.strftime('%Y-%m-%d %H:%M:%S')}"
			f"&&jingdu1={min_lon}&&jingdu2={max_lon}&&weidu1={min_lat}&&weidu2={max_lat}&&height1=&&height2="
			f"&&zhenji1={minimum_magnitude}&&zhenji2=&&callback=jQuery180017662835951203926_1727276133223&_={timeStamp}"
			)
		
		response = requests.get(url, verify=False)  
		
		# encoding and decoding 
		encoding=cchardet.detect(response.content)['encoding']
		html=response.content.decode(encoding)
		
		json_data = re.sub(r'jQuery\d+_\d+\(', '', html)  
		json_data = json_data[:-1] 
		
		json_data = json.loads(json_data)
		
		all_data = []
		for i in json_data['shuju']:
			all_data.append([
				i['O_TIME'],  # time
				i['EPI_LAT'],  # lat
				i['EPI_LON'],  # lon
				i['M'],  # mag
				i['M_MS'],
				i['EPI_DEPTH'],  # dep
				i['LOCATION_C'],  # reference location
				])
			
		df = pd.DataFrame(all_data, columns=['time', 'latitude', 'longitude', 'magnitude', 'Ms', 'depth', 'location'])
		
		os.makedirs("raw", exist_ok=True)
		
		filename = f"raw/page{page}.csv"
		
		df.to_csv(filename, index=False, encoding='utf-8')
		print(f"Data saved to {filename}")
		filenames.append(filename)
	return filenames

def download_China_data_github():
	url = (
		"https://raw.githubusercontent.com/Weixi-tian/CENC_Earthquake_Catalog/refs/heads/main/Dataset/20240509_china3ms.csv"
	)

	filenames = f"raw/20240509_china3ms.csv"
	os.makedirs("raw", exist_ok=True)
	urllib.request.urlretrieve(url, filenames)
	return filenames


def combine_csv_files(filenames, destination_path, chunksize=100000):
	with open(destination_path, 'w') as wfd:
		for i, f in enumerate(filenames):
			for chunk in pd.read_csv(f, chunksize=chunksize):
				chunk.to_csv(wfd, header=(i == 0), index=False)



def fmd(mag, mbin):
	mag = np.array(mag)
	mi = np.arange(min(np.round(mag/mbin)*mbin), max(np.round(mag/mbin)*mbin),mbin)

	nbm = len(mi)
	cumnbmag = np.zeros(nbm)
	nbmag = np.zeros(nbm)

	for i in range(nbm):
		cumnbmag[i] = sum((mag > mi[i]-mbin/2)) 
	cumnbmagtmp = np.append(cumnbmag,0)
	nbmag = abs(np.ediff1d(cumnbmagtmp))

	res = {'m':mi, 'cum':cumnbmag, 'noncum':nbmag}
	return res

def maxc(mag, mbin):
	FMD = fmd(mag, mbin)
	if len(FMD['noncum'])>0:
		Mc = FMD['m'][np.where(FMD['noncum']==max(FMD['noncum']))[0]][0]
	else:
		Mc = None
	return Mc


def load_CN_borders(path):
	with open(path) as CN_borders:
		context_borders = CN_borders.read()
		blocks_borders = [cnt for cnt in context_borders.split('>') if len(cnt.split()) > 0]
		borders = []
		for block_border in blocks_borders:
			clean_block_border = "\n".join([line for line in block_border.splitlines() if line.strip() and not line.strip().startswith("#")])
			if clean_block_border:
				borders.append(np.fromstring(clean_block_border, dtype=float, sep=' '))
	return borders


def load_CN_faluts(path):
	with open(path) as CN_faults:
		context_faults = CN_faults.read()
		blocks_faults = [cnt for cnt in context_faults.split('>') if len(cnt.split()) > 0]
		faluts = []
		for block_falut in blocks_faults:
			clean_block_fault = "\n".join([line for line in block_falut.splitlines() if line.strip() and not line.strip().startswith("#")])
			if clean_block_fault:
				faluts.append(np.fromstring(clean_block_fault, dtype=float, sep=' ')) 
	return faluts


def plot_faluts(faluts,ax,min_lon,max_lon,min_lat,max_lat):
	for point in faluts:
		if len(point) > 1 and len(point) % 2 == 0:
			lons, lats = point[0::2], point[1::2]

			filtered_lons = []
			filtered_lats = []
			for lon, lat in zip(lons, lats):
				if min_lon <= lon <= max_lon and min_lat <= lat <= max_lat:
					filtered_lons.append(lon)
					filtered_lats.append(lat)
					
					if len(filtered_lons) > 1:
						ax.plot(point[0::2], point[1::2], '-', color='#5C4033', transform=ccrs.PlateCarree(),zorder=10,linewidth=0.3,alpha=0.5)
					else:
						continue

def plot_borders(borders,ax):
	for line in borders:

		if len(line) > 1 and len(line) % 2 == 0:
			ax.plot(line[0::2], line[1::2], '-', color='#2F2F2F', transform=ccrs.PlateCarree(),zorder=100,linewidth=0.7,alpha=0.6) 
		else:
			continue 

def points(lats, lons):
    pg = Polygon(np.load('/home/tianweixi/Programe/EarthquakeNPP_CSEP_China/Datasets/CENC/data/CSEP_COLLECTION_REGION.npy'))
    return np.array([pg.contains(Point(lo, la)) for lo, la in zip(lons, lats)]) 

def points_CSES(lats, lons):
    pg = Polygon(np.load('/home/tianweixi/Programe/EarthquakeNPP_CSEP_China/Datasets/CENC/data/CSES_REGION.npy'))
    return np.array([pg.contains(Point(lo, la)) for lo, la in zip(lons, lats)]) 

def deg2rad(deg):
    return deg * np.pi / 180

def rad2deg(rad):
    return rad * 180 / np.pi

def azimuthal_equidistant_projection(latitude, longitude, center_latitude, center_longitude):
	R = 6371  # Earth's radius in kilometers
	phi1 = np.radians(center_latitude)
	phi2 = np.radians(latitude)
	delta_lambda = np.radians(longitude - center_longitude)

	delta_sigma = np.arccos(np.sin(phi1) * np.sin(phi2) + np.cos(phi1) * np.cos(phi2) * np.cos(delta_lambda))
	azimuth = np.arctan2(np.sin(delta_lambda), np.cos(phi1) * np.tan(phi2) - np.sin(phi1) * np.cos(delta_lambda))

	x = R * delta_sigma * np.cos(azimuth)
	y = R * delta_sigma * np.sin(azimuth)
	return x, y

# new version and would be more precise
def new_azimuthal_equidistant_projection(lat, lon, lat0, lon0, R=6371):
    """
    Forward azimuthal equidistant projection.
    Converts (lat, lon) to (x, y) with respect to a center (lat0, lon0).
    Parameters:
    - lat, lon: Coordinates to project (degrees)
    - lat0, lon0: Center of the projection (degrees)
    - R: Radius of the sphere (default: Earth radius in km)
    Returns:
    - x, y: Projected coordinates (km)
    """
    lat, lon, lat0, lon0 = map(deg2rad, [lat, lon, lat0, lon0])
    delta_lambda = lon - lon0
    c = np.arccos(np.sin(lat0) * np.sin(lat) + np.cos(lat0) * np.cos(lat) * np.cos(delta_lambda))
    k = np.where(c == 0, 0, R * c / np.sin(c))
    y = k * np.cos(lat) * np.sin(delta_lambda)
    x = k * (np.cos(lat0) * np.sin(lat) - np.sin(lat0) * np.cos(lat) * np.cos(delta_lambda))
    return x, y

def azimuthal_equidistant_inverse(x, y, lat0, lon0, R=6371):
    """
    Inverse azimuthal equidistant projection.
    Converts (x, y) back to (lat, lon) from a center (lat0, lon0).
    Parameters:
    - x, y: Projected coordinates (km)
    - lat0, lon0: Center of the projection (degrees)
    - R: Radius of the sphere (default: Earth radius in km)
    Returns:
    - lat, lon: Geographic coordinates (degrees)
    """
    lat0, lon0 = deg2rad(lat0), deg2rad(lon0)
    r = np.sqrt(x**2 + y**2)
    c = r / R
    lat = np.where(r == 0, lat0, np.arcsin(np.cos(c) * np.sin(lat0) + (x * np.sin(c) * np.cos(lat0) / r)))
    lon = lon0 + np.arctan2(y * np.sin(c), r * np.cos(lat0) * np.cos(c) - x * np.sin(lat0) * np.sin(c))
    return rad2deg(lat), rad2deg(lon)



# # Plotting Section

def load_json_data(filepath):
    with open(filepath, 'r') as f:
        return json.load(f)

def extract_parameters(data, parameter):
    """
	extract the parameters, and combine them as alist 
    input:
        data (list):  list of dict
        parameter (str): name of parameter
    return:
        list
    """
    output = []
    for results in data:
        if parameter in results:
            value = results[parameter]
            if isinstance(value, (list, tuple)):
                output.extend(value)
            else:
                output.append(value) 
    return output

def combined_parameters_and_catalog(parameters,catalog,length):
    """
    Input:
        parameters : list of dict

        catalog : pandas.DataFrame
            - `catalog` is Pandas DataFrame

        length : int
            - `length` represents the length of NaN column

    Output:
        pandas.DataFrame"
        "Return a df including catalog with their parameters information
    """
	
    all_parameters_df = pd.DataFrame() 

    for key in parameters[0].keys():
        output = extract_parameters(parameters, key)

        if isinstance(output, list) and isinstance(output[0], (list, np.ndarray)):
            output = np.array(output)  
            nan_padding = [[np.nan] * output.shape[1]] * length
            output_padded = nan_padding + output.tolist() 
            output_df = pd.DataFrame({key: output_padded})

            all_parameters_df = pd.concat([all_parameters_df, output_df], axis=1)
    return pd.concat([catalog, all_parameters_df],axis=1)


#rescale values from normalization to original coordinate
def rescale_from_normalization_to_actual_distance(normazation_value,scales,bias):
    rescale_value = normazation_value * scales + bias
    return rescale_value

#Gaussian pdf calculation(# 定义一维高斯分布的概率密度函数 (PDF))
def gaussian_1d_pdf(distances_km,sigma):
    return np.exp(-distances_km**2 / (2 * sigma**2)) / (np.sqrt(2 * np.pi) * sigma)

#Gaussian pdf calculation(# 定义二维高斯分布的概率密度函数 (PDF))
def gaussian_2d_pdf(x, y, mu, sigma_x, sigma_y, rho=0):
    x_mu = x - mu[0]
    y_mu = y - mu[1]
    
    z = (1.0 / (2.0 * np.pi * sigma_x * sigma_y * np.sqrt(1 - rho**2))) * \
        np.exp(- (1.0 / (2 * (1 - rho**2))) * 
               ( (x_mu**2 / sigma_x**2) + 
                 (y_mu**2 / sigma_y**2) - 
                 (2 * rho * x_mu * y_mu) / (sigma_x * sigma_y) ))
    return z

def simulate_aftershock_place(log10_d, gamma, rho, mi, mc,sample_point =300000):
    # x and y offset in km
    d = np.power(10, log10_d)
    d_g = d * np.exp(gamma * (mi - mc))
    y_r = np.random.uniform(size=sample_point)
    r = np.sqrt(np.power(1 - y_r, -1 / rho) * d_g - d_g)
    phi = np.random.uniform(0, 2 * np.pi, size=sample_point)

    x = r * np.sin(phi)
    y = r * np.cos(phi)

    return x, y

def space_decay(spatial_distance_squared, mc, m, d, gamma, rho):
	d = np.power(10,d)
	return 1 / np.power((spatial_distance_squared + d * np.exp(gamma * (m - mc))), (1 + rho))

def hav(theta):
    return np.square(np.sin(theta / 2))

def haversine(lat_rad_1, lat_rad_2, lon_rad_1, lon_rad_2, earth_radius=6.3781e3):
    """
    Calculates the distance on a sphere.
    """
    d = (
        2
        * earth_radius
        * np.arcsin(
            np.sqrt(
                hav(lat_rad_1 - lat_rad_2)
                + np.cos(lat_rad_1) * np.cos(lat_rad_2)
                * hav(lon_rad_1 - lon_rad_2)
            )
        )
    )
    return d

def compute_dist_squared_from_history_events(history_events, lat_rads: np.ndarray, long_rads: np.ndarray, earth_radius=6.3781e3):
    """
    Computes squared distance between historical earthquake event and all grid points.
    """
    lat_ref = np.full(lat_rads.shape, history_events[0])  
    lon_ref = np.full(long_rads.shape, history_events[1]) 
    return np.square(haversine(lat_ref, lat_rads, lon_ref, long_rads, earth_radius))


