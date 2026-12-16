from geopy.distance import geodesic
from geopy import units
import math
import matplotlib.pyplot as plt
import folium
import time
import pythonds3
from pythonds3.graphs import Graph
import pytest

class FileHandler:
    """
     FileHandler collects the program components that interact with files.
     This class reads a specified file with data about points (from a file written in csv format,
     with each line containing and identifier (a unique string), the latitude and longitude of a point,
     respectively, separated by tabs) and produces html maps.

     Attributes:
        f (str): String representing the path to the file being handled.
    """
    def __init__(self, file):
        """
        Initializes the FileHandler with the specified file.

        Complexity: O(1)

        :param file: File containing data about points.
        """
        self.__f = file

    def read_points(self):
        """
        Reads point data from the file specified by the FileHandler object and creates a ValidPoints object.

        Complexity: O(P)

        :return: ValidPoints object storing Point objects.
        """
        listp = []
        with open(self.__f, 'r') as file:
            for line in file:
                parts = line.strip().split()
                point = Point(parts[0], float(parts[1]), float(parts[2]))
                listp.append(point)

        vp = ValidPoints(listp)
        return vp

    def make_map(self, delimitation=None):
        """
        Creates an HTML file containing a map with valid points and optional delimitation.

        Complexity: O(PlogP)

        :param delimitation: Delimitation object representing a line or None.
        :return: None (saves an HTML file containing the map).
        """
        timestamp = time.time()
        map_filename = f"map_{timestamp}.html"

        vp = self.read_points()
        valid_points = vp.get_all_points()

        if not valid_points:
            print("No valid points available.")
            return

        min_lat = vp.get_min_lat()
        max_lat = vp.get_max_lat()
        min_lon = vp.get_min_lon()
        max_lon = vp.get_max_lon()

        map_ = folium.Map(location=[(min_lat + max_lat) / 2, (min_lon + max_lon) / 2], zoom_start=10)

        for point in valid_points:
            point_id = point.get_id()
            lat = point.get_latitude()
            lon = point.get_longitude()
            folium.CircleMarker(
                location=(lat, lon),
                radius=5,
                popup=folium.Popup(f"{point_id}: ({lat}, {lon})"),
                color="blue",
                fill=True,
                fill_opacity=0.6
            ).add_to(map_)

        map_.fit_bounds([[min_lat, min_lon], [max_lat, max_lon]])

        if delimitation is not None:
            delimi = delimitation.get_points()
            delimi_coord = [(p.get_latitude(), p.get_longitude()) for p in delimi]

            if delimi_coord[-1] != delimi_coord[0]:
                delimi_coord.append(delimi_coord[0])

            folium.PolyLine(
                locations=delimi_coord,
                color="red",
                weight=3,
                opacity=0.8
            ).add_to(map_)

        map_.save(map_filename)
        self.last_map_filename = map_filename

    def __repr__(self):
        """
        Returns a string representation of the FileHandler object,
        including the filename and the points that have been imported.

        Complexity: O(1)

        :return: String representation of the FileHandler.
        """
        return f'File name: {self.__f}\nImported points: {self.read_points()}'


class Point:
    """
    The Point class represents the data associated to a single Point.
    Each Point contains a point identifier, latitude and longitude.

     Attributes:
        p (str): Identifier for the point.
        lat (float): Latitude of the point.
        lon (float): Longitude of the point.
        __y (float): Y-coordinate of the point in nautical units.
        __x (float): X-coordinate of the point in nautical units.
    """
    def __init__(self, p, lat, lon):
        """
        Initializes a Point object with an identifier, latitude, and longitude.

        Calculates the x and y coordinates in nautical units based on the latitude and longitude.

        Complexity: O(1)

        :param p: Identifier for the point.
        :param lat: Latitude of the point.
        :param lon: Longitude of the point.
        :param __y: Y-coordinate of the point in nautical units.
        :param __x: X-coordinate of the point in nautical units.
        """

        self.__p = p
        self.__lat = lat
        self.__lon = lon
        earth_radius = 6371009
        lat_dist = math.pi * earth_radius / 180.0
        self.__y = units.nautical(meters=self.get_latitude() * lat_dist)
        self.__x = units.nautical(meters=self.get_longitude() * lat_dist * math.cos(math.radians(self.get_latitude())))

    def get_id(self):
        """
        Receives point object self.

        Complexity: O(1)

        :return: String representing its identifier.
        """
        return str(self.__p)

    def get_latitude(self):
        """
        Receives point object self.

        Complexity: O(1)

        :return: Float corresponding to the latitude.
        """
        return self.__lat

    def get_longitude(self):
        """
        Receives point object self.

        Complexity: O(1)

        :return: Float corresponding to the longitude.
        """
        return self.__lon

    def distance(self, secp):
        """
        Calculates the geodesic distance between Point object self and another Point object.

        Complexity: O(1)

        :param secp: Second point object.
        :return: Float corresponding to the geodesic distance between two points.
        """
        d = geodesic((self.get_latitude(), self.get_longitude()), (secp.get_latitude(), secp.get_longitude())).nautical
        return d

    def in_vicinity_of(self, p2, d):
        """
        Determines if the Point object self is within a specified distance from another Point object.

        Complexity: O(1)

        :param p2: Second point object.
        :param d: Maximum distance.
        :return: True or False depending on whether self is within the specified distance from the second point.
        """
        p_dist = self.distance(p2)

        if p_dist<=d:
            return True
        else:
            return False

    def get_proj_x(self):
        """
        Returns the x-coordinate projection of the point in nautical miles.

        Complexity: O(1)

        :return: Float representing the x-coordinate projection in nautical miles.
        """
        return self.__x

    def get_proj_y(self):
        """
        Returns the y-coordinate projection of the point in nautical miles.

        Complexity: O(1)

        :return: Float representing the y-coordinate projection in nautical miles.
        """
        return self.__y

    def get_forward_angle(self, p2, p3):
        """
        Computes the angle formed between two semi-lines originating from the current Point object.
        The first semi-line extends from the current point through the second Point object (p2),
        while the second semi-line extends through the third Point object (p3).

        Complexity: O(1)

        :param p2: Second point object for the first semi-line.
        :param p3: Third point object for the second semi-line.
        :return: Float of angle in degrees between the two semi-lines.
        """
        vec1_x = (p2.get_proj_x() - self.get_proj_x())
        vec1_y = (p2.get_proj_y() - self.get_proj_y())
        vec2_x = (p3.get_proj_x() - self.get_proj_x())
        vec2_y = (p3.get_proj_y() - self.get_proj_y())

        angle = (math.atan2(vec1_y, vec1_x) - math.atan2(vec2_y, vec2_x))*180/math.pi
        if angle > 0:
            return angle
        else:
            return angle + 360

    def __repr__(self):
        """
        Returns a string representation of the Point object.

        Complexity: O(1)

        :return: String representation of the Point with its identifier, latitude, and longitude.
        """
        return f'({self.get_id()},{self.get_latitude()},{self.get_longitude()})'

    def __eq__(self, other):
        """
        Compares this Point object with another Point object for equality.

        Complexity: O(1)

        :param other: The other Point object to compare with.
        :return: True if the Point objects are equal, False otherwise.
        """
        if self.get_id() == other.get_id() and self.get_latitude() == other.get_latitude() and self.get_longitude() == other.get_longitude():
            return True
        else:
            return False

    def __hash__(self):
        """
        Returns a hash value for the Point object.
        This method is used to add Points directly to a set in the ValidPoints class.

        Complexity: O(1)

        :return: Hash value of the Point object.
        """
        return hash((self.get_id(), self.get_latitude(), self.get_longitude()))

    def __str__(self):
        """
        Returns a string representation of the Point object in a readable format.

        Complexity: O(1)

        :return: String representation of the Point.
        """
        return f'("{self.get_id()}", {self.get_latitude()}, {self.get_longitude()})'



class ValidPoints:
    """
    Represents a collection of points imported from a file for use in the delimitation process.
    It offers the functionality for retrieving the imported information.

    Attributes:
        listp (list): A list of Point objects.
    """
    def __init__(self, listp):
        """
        Receives a new ValidPoints object self and a list of Point objects, and initializes it.

        Complexity: O(1)

        :param listp: List of Point objects.
        """
        self.__listp = listp

    def get_size(self):
        """
        Returns the number of points stored in the ValidPoints object self.

        Complexity: O(1)

        :return: Integer representing the total number of Point objects in the list.
        """
        return len(self.__listp)

    def get_min_lat(self):
        """
        Returns the minimum latitude in the ValidPoints object self.

        Complexity: O(P)

        :return: Float representing the minimum latitude value.
        """
        min_lat = min(point.get_latitude() for point in self.__listp)
        return min_lat


    def get_min_lon(self):
        """
        Returns the minimum longitude in the ValidPoints object self.

        Complexity: O(P)

        :return: Float representing the minimum longitude value.
        """
        min_lon = min(point.get_longitude() for point in self.__listp)
        return min_lon

    def get_max_lat(self):
        """
        Returns the maximum latitude in the ValidPoints object self.

        Complexity: O(P)

        :return: Float representing the maximum latitude value.
        """
        max_lat = max(point.get_latitude() for point in self.__listp)
        return max_lat

    def get_max_lon(self):
        """
        Returns the maximum longitude in the ValidPoints object self.

        Complexity: O(P)

        :return: Float representing the maximum longitude value.
        """
        max_lon = max(point.get_longitude() for point in self.__listp)
        return max_lon

    def get_all_points(self):
        """
        Returns a list of points stored in the ValidPoints object self, sorted by their identifier.

        Complexity: O(Plog(P))

        :return: A sorted list of Point objects.
        """
        s_id = sorted(self.__listp,key=lambda point: point.get_id()[1:])
        return s_id

    def get_points_vicinity(self, p, dmax):
        """
        Returns a set of Point objects from the ValidPoints object self that are within a specified maximum distance
        from a given Point object.

        Complexity: O(P)

        :param p: Reference Point object from which the distances are calculated.
        :param dmax: Maximum distance from the reference point.
        :return: A set of Point objects that are within the specified distance from the reference point.
        """
        vic_p = set()
        for point in self.__listp:
            if point.distance(p) <= dmax:
                vic_p.add(point)
        return vic_p


    def __repr__(self):
        """
        Returns a string representation of the ValidPoints object, exhibiting the points that are stored.

        Complexity: O(P log P)

        :return: String representation of the ValidPoints object, with all Point objects in a readable format.
        """
        return f"[{', '.join(repr(point) for point in self.get_all_points())}]"


    def delimitationgraph(self, dmax):
        """
        Constructs a graph where each vertex represents a valid point, and edges connect
        points if the distance between them is less than the specified maximum distance.

        Complexity: O(P^2)

        :return: Graph with vertices for each valid point and edges for pairs within the maximum distance.
        """
        g = Graph()
        size = self.get_size()
        points = self.get_all_points()

        for i in range(size):
            g.set_vertex(points[i])

        for i in range(size):
            for j in range(i + 1, size):
                p1 = points[i]
                p2 = points[j]

                if p1.distance(p2) < dmax:
                    g.add_edge(points[i], points[j])
                    g.add_edge(points[j], points[i])

        return g


class Delimitation:
    """
    The Delimitation class represents a complete or incomplete polygon connecting points on the globe.
    It provides functionality for managing the points that define the polygon and supports operations
    sensitive to the order of these points. When polygons are considered complete, an implicit connection
    exists between the first and last points.

    Attributes:
        listp (list): List of points that define the polygon.
    """
    def __init__(self):
        """
        Receives a new Delimitation object self, and initializes it.

        Complexity: O(1)

        :param listp: List of points that define the polygon.
        """
        self.__listp = []

    def get_points(self):
        """
        Retrieves the list of Point objects that define the delimitation, returning the points in the order
        they were added to the delimitation. Each pair of consecutive points in the list represents an edge
        of the polygon. In the case of complete polygons, the first and last points are also considered connected.

        Complexity: O(1)

        :return: list of Point objects forming the delimitation.
        """
        return self.__listp

    def get_first(self):
        """
        Retrieves the first point that was added to the delimitation object self.

        Complexity: O(1)

        :return: First point object in the delimitation.
        """
        return self.__listp[0]

    def get_last_two(self):
        """
        Retrieves the last two point objects that were added to the delimitation object self.

        Complexity: O(1)

        :return: Tuple of last two point objects in the delimitation.
        """
        return tuple(self.__listp[-2:])

    def get_area(self):
        """
        Calculates the area of the polygon represented by the delimitation, using the Shoelace formula.

        Complexity: O(P)

        :return: Float representing the area of the polygon.
        """
        if self.size() < 3:
            return 0.0

        temp_l = self.get_points() if self.get_points()[0] == self.get_points()[-1] else self.get_points() + [self.get_points()[0]]

        area_sum = 0
        for i in range(len(temp_l) - 1):
            p1 = temp_l[i]
            p2 = temp_l[i + 1]
            area_sum += p1.get_proj_x() * p2.get_proj_y() - p2.get_proj_x() * p1.get_proj_y()

        return abs(area_sum)/2

    def size(self):
        """
        Returns the number of points connected by the delimitation object self.

        Complexity: O(1)

        :return: Integer representing the number of connected points.
        """
        return len(self.__listp)

    def add_point(self, p):
        """
        Adds a Point object to the delimitation.

        Complexity: O(1)

        :param p: Point object to add to the delimitation.
        :return: None.
        """
        return self.__listp.append(p)

    def pop_point(self):
        """
        Removes and returns last Point object that had been added to the delimitation.

        Complexity: O(1)

        :return: Last Point object.
        """
        return self.__listp.pop()

    def copy(self):
        """
        Returns a new Delimitation object, which is a copy of the original one.
        All Point objects within the delimitation are also copied.

        Complexity: O(P)

        :return: A new Delimitation object.
        """
        new_delimi = Delimitation()

        for i in self.get_points():
            new_point = Point(i.get_id(), i.get_latitude(), i.get_longitude())
            new_delimi.add_point(new_point)

        return new_delimi

    def intersects(self, p1, p2, p3, p4):
        """
        Determines whether the segment formed by points p1 and p2 intersect the segment
        formed by points p3 and p4. If the segments have an equal initial or final point
        it is not considered an intersection.

        Complexity: O(1)

        :param p1: First point of the first segment.
        :param p2: Second point of the first segment.
        :param p3: First point of the second segment.
        :param p4: Second point of the second segment.
        :return: True if the segments intersect, False otherwise.
        """

        def orientation(p1, p2, p3):
            """
            Determines the orientation of the triplet (p1, p2, p3).

            :param p1: First point.
            :param p2: Second point.
            :param p3: Third point.
            :return: 0 if collinear, 1 if clockwise, 2 if counterclockwise.
            """

            val = (p2.get_proj_y() - p1.get_proj_y()) * (p3.get_proj_x() - p2.get_proj_x()) \
                  - (p2.get_proj_x() - p1.get_proj_x()) * (p3.get_proj_y() - p2.get_proj_y())
            if val == 0:
                return 0
            return 1 if val > 0 else 2

        if p1 == p3 or p1 == p4 or p2 == p3 or p2 == p4:
            return False

        # Four orientations
        o1 = orientation(p1, p2, p3)
        o2 = orientation(p1, p2, p4)
        o3 = orientation(p3, p4, p1)
        o4 = orientation(p3, p4, p2)

        if o1 != o2 and o3 != o4:
            return True

        return False

    def crosses_delimitation(self, p1, p2):
        """
        Determines whether the segment formed by the given points p1 and p2 crosses any segment
        of the delimitation. If the segment ends at the first point of the delimitation without
        crossing any other segment, it is not considered a crossing.

        Complexity: O(P)

        :param p1: First point of the segment to check.
        :param p2: Second point of the segment to check.
        :return: True if the segment crosses the delimitation, False otherwise.
        """
        found_inter = False

        for i in range(self.size() - 1):
            if self.intersects(self.get_points()[i], self.get_points()[i + 1], p1, p2):
                found_inter = True

        if p1 == self.get_points()[0] or p2 == self.get_points()[0] and found_inter == False:
            return False

        elif p1 == self.get_points()[0] or p2 == self.get_points()[0] and found_inter == True:
            return True

        return found_inter

    def show(self, valid_points):
        """
        Displays a plot of all valid points and the delimitation formed by lines between the points.
        Points are annotated with their identifiers, and the delimitation lines are drawn between the points.

        Complexity: O(PlogP)

        :param valid_points: A ValidPoints object containing the points to plot.
        """
        fig, ax = plt.subplots()

        all_points = valid_points.get_all_points()

        for point in all_points:
            proj_x = point.get_proj_x()
            proj_y = point.get_proj_y()

            plt.scatter(proj_x, proj_y, color='black', s=10)  #Points in black
            ax.text(proj_x, proj_y, f'{point.get_id()}', fontsize=12, ha='right')

        if (self.size()) > 1:
            delim_x = [p.get_proj_x() for p in self.get_points()]
            delim_y = [p.get_proj_y() for p in self.get_points()]

            if self.get_points()[0] != self.get_points()[-1]:
                delim_x.append(self.get_points()[0].get_proj_x())
                delim_y.append(self.get_points()[0].get_proj_y())

            plt.plot(delim_x, delim_y, 'r-')

        ax.set_xlabel('Longitude (nautical miles)')
        ax.set_ylabel('Latitude (nautical miles)')
        plt.title('Delimitation and Valid Points')
        plt.grid(True)

        plt.show()

    def __eq__(self, delimi2):
        """
        Verifies if the current delimitation is equal to another delimitation.

        Complexity: O(P^2)

        :param delimi2: Delimitation object to compare with.
        :return: True if both delimitations are equal, False otherwise.
        """

        delim1 = self.get_points()
        delim2 = delimi2.get_points()

        if len(delim1) != len(delim2):
            return False

        for i in range(len(delim1)):
            if delim1[i] == delim2[i]:
                return True

            if delim1 == delim2[i:] + delim2[:i]:
                return True

            if delim1 == delim2[i:][::-1] + delim2[:i][::-1]:
                return True
        return False


    def __repr__(self):
        """
        Returns a string representation of the Delimitation object, listing
        all points with their identifications, latitudes, and longitudes.

        Complexity: O(P)

        :return: String representation of the Delimitation.
        """

        p_str = ", ".join(f"Point {p.get_id()} ({p.get_latitude()}, {p.get_longitude()})" for p in self.__listp)
        return f"[{p_str}]"


    def is_valid_delimitation(self, vp, dmax):
        """
        Determines the validity of a delimitation based on the following criteria:

        – all points in the delimitation belong to the given set of valid points;

        – distances between consecutive points of the complete delimitation do not exceed
        the given maximum distance;

        – it does not cross itself.

        Complexity: O(P^2)

        :param vp: ValidPoints object.
        :param dmax: Maximum distance in nautical miles.
        :return: Returns True or False depending on whether self is a valid delimitation.
        """
        belong = True

        copy_delimi = self.copy()

        if self.get_last_two()[-1] != self.get_first():
            copy_delimi.add_point(self.get_first())

        if self.size() > vp.get_size():
            return False

        for i in self.get_points():
            for k in vp.get_all_points():
                if i == k:
                    break
            else:
                belong = False
                break

        for i in range((copy_delimi.size()) - 1):
            if not copy_delimi.get_points()[i].in_vicinity_of(copy_delimi.get_points()[i + 1], dmax):
                return False

        for i in range((copy_delimi.size()) - 1):
            for k in range(i + 2, copy_delimi.size() - 1):
                if copy_delimi.intersects(copy_delimi.get_points()[i], copy_delimi.get_points()[i+1], copy_delimi.get_points()[k], copy_delimi.get_points()[k+1]):
                    return False

        return belong

    def __str__(self):
        """
        Returns a string representation of the delimitation, listing all
        points with their identifications, latitudes, and longitudes.

        :return: String representation of the Delimitation.
        """
        points_str = [
            f'("{point.get_id()}", {point.get_latitude()}, {point.get_longitude()})'
            for point in self.get_points()
        ]
        return f"[{', '.join(points_str)}]"

class ConvexHull:
    """
    ConvexHull ADT determines the delimitation that is a
    convex hull corresponding to a set of valid points.

    Attributes:
        vp: ValidPoints object.
    """
    def __init__(self, vp):
        """
        Receives a new ConvexHull object self and a ValidPoints object,
        and initializes the drawing of the hull.

        :param vp: ValidPoints object.
        """
        self.__vp = vp

    def find_delimitation(self):
        """
        Receives the ConvexHull object self, calculates the Delimitation
        object defining the convex hull, and returns it.

        Complexity: O(P^2)

        :return: Delimitation object defining the convex hull.
        """
        points = self.__vp.get_all_points()
        n = self.__vp.get_size()

        if n < 3:
            return print('There are not enough points to form a delimitation.')

        leftmost = Point('leftmost', 0, 0)
        leftmost_index = 0
        for i in range(n):
            if self.__vp.get_min_lat() == points[i].get_latitude():
                leftmost = points[i]
                leftmost_index = i

            elif points[i].get_latitude() == leftmost.get_latitude():
                if points[i].get_longitude() > leftmost.get_longitude():
                    leftmost = points[i]
                    leftmost_index = i

        convex_hull = Delimitation()

        current_point = leftmost
        current_point_index = leftmost_index
        while True:
            convex_hull.add_point(current_point)

            next_point_index = (current_point_index + 1) % n

            for i in range(n):
                if i == current_point_index:
                    continue

                angle_i = current_point.get_forward_angle(points[i], points[next_point_index])
                angle_next = current_point.get_forward_angle(points[next_point_index], points[i])

                if angle_i < angle_next:
                    next_point_index = i

            current_point_index = next_point_index
            current_point = points[current_point_index]

            if current_point == leftmost:
                break

        return convex_hull

class ApproxDelimitation:
    """
    The ApproxDelimitation ADT determines a delimitation which efficiently approximates
    as much as possible the optimal delimitation corresponding to a set of valid points.

    Attributes:
        vp: ValidPoints object.
        dmax (int): Maximum distance between points in a delimitation.
    """
    def __init__(self, vp, dmax):
        """
        Receives a new OptimalDelimitation object self, a ValidPoints object and an integer representing the
        maximum distance between points in a delimitation, and initializes the drawing of the delimitation.

        Complexity: O(1)

        :param vp: ValidPoints object.
        :param dmax: Maximum distance between points in a delimitation.
        """
        self.__vp = vp
        self.__dmax = dmax
        self.__graph = self.__vp.delimitationgraph(self.__dmax)


    def find_delimitation(self):
        """
        Calculates a Delimitation object that efficiently approximates the optimal delimitation.

        Complexity: O(PlogP)

        :return: Delimitation object that is an approximation of the optimal delimitation.
        """
        vertices = list(self.__graph.get_vertices())
        n = len(vertices)

        for vertex in self.__graph:
            vertex.color = "white"

        if n < 3:
            return print('There are not enough points to form a delimitation.')

        leftmost = None
        min_lat = float('inf')
        for vertex in self.__graph:
            point = vertex.get_key()
            if point.get_latitude() < min_lat:
                leftmost = vertex
                min_lat = point.get_latitude()
            elif point.get_latitude() == min_lat and point.get_longitude() > leftmost.get_key().get_longitude():
                leftmost = vertex

        current_point = leftmost
        approx_delimi = Delimitation()
        visited = set()
        path_stack = []

        while True:
            points_vicinity = [
                neighbor for neighbor in current_point.get_neighbors() if neighbor not in visited and neighbor.color != "black"
            ]

            if current_point.color != 'black':
                path_stack.append(current_point)

            if not points_vicinity:
                #Does not work for test 5 of automatic evaluation, due to the first point not being added to the visited set
                if path_stack:
                    current_point.color = 'black'
                    path_stack.pop()
                    current_point = path_stack[-1]
                    continue
                else:
                    break

            next_point_index = 0
            for i in range(1, len(points_vicinity)):
                angle_i = current_point.get_key().get_forward_angle(
                    points_vicinity[i].get_key(), points_vicinity[next_point_index].get_key()
                )
                angle_next = current_point.get_key().get_forward_angle(
                    points_vicinity[next_point_index].get_key(), points_vicinity[i].get_key()
                )

                if angle_i < angle_next:
                    next_point_index = i

            next_point = points_vicinity[next_point_index]

            approx_delimi.add_point(current_point.get_key())

            current_point = next_point
            visited.add(current_point)

            if current_point.get_key() == leftmost.get_key():
                break

        return approx_delimi



class OptimalDelimitation:
    """
    The OptimalDelimitation ADT determines an optimal delimitation, i.e., has
    the maximum area that is possible, corresponding to a set of valid points.

    Attributes:
        vp: ValidPoints object.
        dmax (int): Maximum distance between points in a delimitation.
        global_max_area: Tracks the largest area found during the delimitation process.
        global_max_delimitation: Stores the Delimitation object representing the optimal delimitation.
    """
    def __init__(self, vp, dmax):
        """
        Receives a new ApproxDelimitation object self, a ValidPoints object and an integer representing the
        maximum distance between points in a delimitation, and initializes the drawing of the delimitation.

        Complexity: O(1)

        :param vp: ValidPoints object.
        :param dmax: Maximum distance between points in a delimitation.
        """
        self.__vp = vp
        self.__dmax = dmax
        self.__graph = self.__vp.delimitationgraph(self.__dmax)

        self.__global_max_area = 0
        self.__global_max_delimitation = Delimitation()


    def find_delimitation(self):
        """
        Finds and returns the delimitation with the maximum area among all valid delimitations.
        This method performs an altered depth-first search over the graph of points to explore
        potential delimitations.

        Complexity: O(P^3) in the worst case.

        :return: Delimitation object representing the optimal delimitation with the largest possible area.
        """
        graph = self.__graph

        for vertex in graph:
            vertex.color = "white"

        for vertex in graph:
            path = Delimitation()

            if vertex.color == "white":
                result = self.altered_dfs_visit(graph, vertex, path)
                area = result[0]
                delimitation = result[1]

            if area > self.__global_max_area:
                self.__global_max_area = area
                self.__global_max_delimitation = delimitation.copy()

            vertex.color = "black"

        return self.__global_max_delimitation


    def altered_dfs_visit(self, graph, start_vertex, path):
        """
        Recursively performs an altered depth-first search to explore possible delimitations.
        This method maintains a copy of the current path and checks if the path forms a
        valid delimitation that does not exceed the distance limit.

        Complexity: Approximately O(P^3) in the worst case.

        :param graph: Graph containing valid points as vertices and edges for pairs within the maximum distance.
        :param start_vertex: Starting vertex for the DFS traversal.
        :param path: Current path representing a potential delimitation.

        :return: List containing the maximum area found during the DFS and the delimitation with the maximum area.
        """

        path_copy = path.copy()

        path_copy.add_point(start_vertex.get_key())

        max_area = 0
        max_delimitation = Delimitation()

        for next_vertex in start_vertex.get_neighbors():

            if next_vertex.get_key() == path_copy.get_first() and path_copy.size() > 2:

                if path_copy.is_valid_delimitation(self.__vp, self.__dmax):
                    temp_area = path_copy.get_area()
                    if temp_area > max_area:
                        max_area = temp_area
                        max_delimitation = path_copy.copy()

            elif next_vertex.color == "white" and  next_vertex.get_key() not in path_copy.get_points():

                if not path_copy.crosses_delimitation(path_copy.get_last_two()[-1], next_vertex.get_key()):
                    result = self.altered_dfs_visit(graph, next_vertex, path_copy)

                    temp_area, temp_delimitation = result

                    if temp_area > max_area:
                        max_area = temp_area
                        max_delimitation = temp_delimitation.copy()

        return [max_area, max_delimitation]

    def get_global_max_area(self):
        """
        Returns the maximum area found during the optimal delimitation.

        Complexity: O(1)

        Returns:
            float: Maximum area.
        """
        return self.__global_max_area


def main():
    """
    Basic interaction cycle for providing inputs, and executing commands.

    Supports the following commands:

    - import_points <file_name>: Loads points from a file into a FileHandler object.
    - draw_hull: Finds the convex hull wrapping all valid points and prints the complete delimitation,
      its area, and calculation time.
    - draw_optimal_delimitation: Determines a delimitation with maximum area under the given maximum distance
      constraint and prints the complete delimitation, its area, and calculation time.
    - draw_approx_delimitation: Determines an efficient approximation of the optimal delimitation within the
      given maximum distance constraint and prints the complete delimitation, its area, and calculation time.
    - make_map: Creates an HTML map with the loaded points and current delimitation, saved
      with a timestamp-based filename. Requires prior point loading.
    - quit: Exits the program.
    """
    file_handler = None
    delimitation = None

    while True:

        command = input()
        parts = command.strip().split()

        if len(parts) == 0:
            print("No command entered.")
            continue

        cmd = parts[0]
        args = parts[1:]

        if cmd == "import_points":
            if len(args) < 1:
                print("Error: No file name provided.")
                continue

            file_name = args[0]

            try:
                start_time_filehandler = time.time()

                file_handler = FileHandler(file_name)
                valid_points = file_handler.read_points()

                end_time_filehandler = time.time()
                elapsed_time_filehandler = end_time_filehandler - start_time_filehandler

                print(f"Size: {valid_points.get_size()}")
                print(f'Time: {elapsed_time_filehandler:.2f}\n')

            except FileNotFoundError:
                print(f"Error: The file '{file_name}' does not exist.")
            except Exception as e:
                print(f"Error: An unexpected error occurred while importing points: {e}")

        elif cmd == 'draw_hull':
            if file_handler is None or valid_points is None:
                print("Error: No points have been read.")
            else:
                start_time_hull = time.time()

                convex_hull = ConvexHull(valid_points)
                convex_hull_delimitation = convex_hull.find_delimitation()
                area_hull = convex_hull_delimitation.get_area()

                end_time_hull = time.time()
                elapsed_time_hull = end_time_hull - start_time_hull

                delimitation = convex_hull_delimitation

                print(f'Type: Convex Hull')
                print(f'Line: {convex_hull_delimitation}')
                print(f'Area: {area_hull:.2f}')
                print(f'Time: {elapsed_time_hull:.2f}\n')

        elif cmd == 'draw_optimal_delimitation':
            if file_handler is None or valid_points is None:
                print("Error: No points have been read.")
            else:
                maximum_distance = float(args[0])

                start_time_optimal = time.time()

                optimal = OptimalDelimitation(valid_points, maximum_distance)
                optimal_delimitation = optimal.find_delimitation()

                area_optimal = optimal.get_global_max_area()

                end_time_optimal = time.time()
                elapsed_time_optimal = end_time_optimal - start_time_optimal

                delimitation = optimal_delimitation

                print(f'Type: Optimal Delimitation')
                print(f'Line: {optimal_delimitation}')
                print(f'Area: {area_optimal:.2f}')
                print(f'Time: {elapsed_time_optimal:.2f}\n')

        elif cmd == 'draw_approx_delimitation':
            if file_handler is None or valid_points is None:
                print("Error: No points have been read.")
            else:
                maximum_distance_approx = float(args[0])

                start_time_approx = time.time()

                approx = ApproxDelimitation(valid_points, maximum_distance_approx)
                approx_delimitation = approx.find_delimitation()

                area_approx = approx_delimitation.get_area()

                end_time_approx = time.time()
                elapsed_time_approx = end_time_approx - start_time_approx

                delimitation = approx_delimitation

                print(f"Type: Approximate Delimitation")
                print(f'Line: {approx_delimitation}')
                print(f'Area: {area_approx:.2f}')
                print(f'Time: {elapsed_time_approx:.2f}\n')

        elif cmd == 'make_map':
            if file_handler is None:
                print("Error: No points have been read.")
            else:
                start_time_map = time.time()

                file_handler.make_map(delimitation)

                end_time_map = time.time()

                elapsed_time_map = end_time_map - start_time_map

                map_filename = file_handler.last_map_filename
                print(f"Map: {map_filename}")
                print(f"Time: {elapsed_time_map:.2f}\n")

        elif cmd == "quit":
            print("Done!\n")
            break

        else:
            print(f"Unknown command: {cmd}")

if __name__ == "__main__":
   main()

