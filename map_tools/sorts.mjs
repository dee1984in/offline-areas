// What the map calls a place, sorted into the few pictures it has for them, and from how near each shows.
// The words are OpenStreetMap's own, which both maps keep: Protomaps as "kind", OpenFreeMap as "subclass".
// 1 shows first, what people steer by; 2 is what they look for; 3 is everything else with a name; 4 is for close up.
// A drive, and a warm phone, only get 1 and 2.
export const SORTS={
 grocery:{1:['supermarket'],2:['grocery','marketplace'],3:['convenience','greengrocer','butcher','deli','delicatessen','seafood','farm','frozen_food','health_food']},
 shop:{1:['mall','department_store','wholesale'],2:['stationery','doityourself','electronics','furniture','variety_store','garden_centre','outdoor','sports','hardware','books','clothes','toys','pet','general','houseware'],
  3:['shoes','jewelry','gift','florist','mobile_phone','optician','cosmetics','alcohol','wine','beverages','tobacco','second_hand','computer','bed','interior_decoration','antiques','confectionery','chocolate','musical_instrument','music','bicycle','copyshop','paint','appliance','fabric','craft','photo','bag','carpet','charity','boutique','accessories','fashion_accessories','perfumery','video_games','hifi','kiosk','newsagent','art','trade','frame','watches','hairdresser','beauty','laundry','dry_cleaning','tailor','travel_agency','hearing_aids','pawnbroker','photographer','massage','electronics_repair','tattoo','cannabis','e-cigarette','pet_grooming','nutrition_supplements','baby_goods','ticket','salon','spices','locksmith','hairdresser_supply','party','leather','stamps','games','model','sewing','lighting','kitchen','tiles','flooring','security','storage_rental','money_lender','money_transfer']},
 food:{2:['restaurant','fast_food','food_court'],3:['bar','pub','biergarten','brewery','nightclub','ice_cream','bakery','pastry']},
 coffee:{2:['cafe','coffee','tea']},
 fuel:{2:['fuel','charging_station']},
 stay:{2:['hotel','motel','hostel','guest_house','bed_and_breakfast','chalet','alpine_hut','camp_site','caravan_site','resort']},
 health:{1:['hospital'],2:['pharmacy','chemist','clinic'],3:['doctors','dentist','veterinary','nursing_home']},
 green:{1:['zoo','national_park'],2:['beach','viewpoint','golf_course','water_park','rest_area','picnic_site'],3:['park','nature_reserve','garden','dog_park','marina','peak','playground','cemetery']},
 sight:{1:['museum','stadium','theme_park','castle'],2:['attraction','theatre','cinema','aquarium'],3:['gallery','arts_centre','artwork','monument','memorial','ice_rink','sports_centre','fitness_centre','bowling_alley','events_venue','amusement_arcade','dojo','dance','casino','planetarium','swimming_pool','studio','music_venue','fountain','ruins','archaeological_site','information']},
 school:{1:['university','college'],3:['library','school','kindergarten','prep_school','childcare','music_school','driving_school','language_school','dancing_school']},
 transit:{1:['station','aerodrome','ferry_terminal','bus_station'],2:['halt','terminal','subway'],4:['bus_stop','tram_stop','platform','bicycle_rental','car_sharing']},
 car:{3:['car','car_repair','car_parts','car_wash','car_rental','tyres','motorcycle','parking','motorcycle_repair','truck_rental','trailer']},
 place:{3:['townhall','courthouse','post_office','police','fire_station','bank','community_centre','place_of_worship','post_depot','social_facility','social_centre','funeral_directors','embassy','prison','conference_centre','animal_shelter','plumber','hvac','electrician','carpenter','printer','coworking_space','insurance','lawyer','estate_agent','company','government','animal_boarding','recycling_centre','toilets','drinking_water']},
};
/** Colours of the names, as the palette calls them. */
export const TINT={food:'spotFood',coffee:'spotFood',grocery:'spotShop',shop:'spotShop',fuel:'spotShop',car:'spotPlain',stay:'spotStay',health:'spotHealth',green:'spotGreen',sight:'spotGreen',school:'spotPlain',transit:'spotPlain',place:'spotPlain'};
export const of=new Map();for(const [sort,by] of Object.entries(SORTS))for(const [near,kinds] of Object.entries(by))for(const k of kinds)of.set(k,{sort,near:+near});
export const kinds=(near,sort)=>[...of].filter(([,v])=>(!near||v.near===near)&&(!sort||v.sort===sort)).map(([k])=>k);
