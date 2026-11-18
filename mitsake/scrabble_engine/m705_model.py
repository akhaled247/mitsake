"""Small pure helpers for the preregistered M705 rack-posterior diagnostic."""
from __future__ import annotations
from collections import Counter
from typing import Iterable

TILE_TYPES=tuple("ABCDEFGHIJKLMNOPQRSTUVWXYZ?")
ARMS=("profile","shared","phase_schedule")

def expected_search_seat(game_index:int)->int:
    return int(game_index)%2

def phase_temperature(mapping:dict,bag_before:int)->float:
    key="bag_count_before_ge_10" if bag_before>=10 else "bag_count_before_lt_10"
    value=float(mapping[key])
    if value<=0:raise ValueError("temperature must be positive")
    return value

def arm_temperatures(profile:str,bag_before:int,models:dict)->dict[str,float]:
    profile_map=models["profile_models"][profile]["temperatures"]
    return {
        "profile":phase_temperature(profile_map,bag_before),
        "shared":phase_temperature(models["shared_map"],bag_before),
        "phase_schedule":6.0 if bag_before>=10 else 3.0,
    }

def rack_distribution(particles:Iterable[tuple[Iterable[str],float]],rack_size:int)->list[float]:
    if rack_size<=0:raise ValueError("rack size must be positive")
    amounts=Counter();total_weight=0.0
    for rack,weight in particles:
        rack=tuple(rack)
        if len(rack)!=rack_size:raise ValueError("particle rack size does not match target")
        w=float(weight)
        if w<0:raise ValueError("particle weight must be nonnegative")
        total_weight+=w
        for token,count in Counter(rack).items():amounts[token]+=w*count/rack_size
    if total_weight<=0:return []
    result=[float(amounts[token]/total_weight) for token in TILE_TYPES]
    if abs(sum(result)-1.0)>1e-8:raise AssertionError(("rack distribution not normalized",sum(result)))
    return result

def uniform_distribution(unseen:dict)->list[float]:
    total=sum(unseen.values())
    if total<=0:raise ValueError("empty unseen tile pool")
    return [float(unseen.get(token,0)/total) for token in TILE_TYPES]

def actual_rack_counts(rack:Iterable)->dict[str,int]:
    counts=Counter("?" if tile.is_blank else tile.letter for tile in rack)
    if any(token not in TILE_TYPES for token in counts):raise ValueError("rack contains an unknown tile type")
    return dict(counts)

def brier(probabilities:list[float],actual:dict,rack_size:int)->float:
    if len(probabilities)!=len(TILE_TYPES) or rack_size<=0:raise ValueError("invalid rack score input")
    if any((not isinstance(p,(int,float))) or p<0 for p in probabilities):raise ValueError("invalid probability")
    if abs(sum(probabilities)-1.0)>1e-8:raise ValueError("probabilities must sum to one")
    return sum((float(probabilities[i])-actual.get(token,0)/rack_size)**2 for i,token in enumerate(TILE_TYPES))/len(TILE_TYPES)
