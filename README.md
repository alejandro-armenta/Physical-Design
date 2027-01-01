<b> netlist partitioning: </b>

- pones esos nodos en su lugar y tamano

- porque eso define el tamano

- hasta aqui no a sido puesto

<b> Chip planning: </b>

- floorplanning

    - locations and dimensions of these shapes based on the areas and aspect ratios

    - reduce wire length and improve timing

    - optimize chip size.

- pin assignment

    - is related to floorplanning is the same.

- power planning

    - power planning builds the power supply network

    - power and ground nets, appropiate supply voltage.


<b> Good chip planning enables better placement and routing solutions.</b>


determine the internal characteristics of the blocks 

external charateristics of the blocks.


## floorplanning

si trae placement finding locations

connection routing wirelength estimation

module shape optimization 

the area of each module

le estas injectando mas informacion 

all potential aspect ratios of each module

the netlist of all external connections to the module.


floorplan area minimization


find a floorplan with minimal total area enclosed by its global bounding box.

floorplan design optimizes the locations and the aspect ratios

se optimiza la ubicacion la orientacion la posicion de los pines la posicion del poder

static timing analysis

the floorplan is modified to shorten critical interconnects 

tienes que rehacer el floorplan si no llega la senal a tiempo


objective functions for floorplanning

# global bounding box

circuit performance yield and manufacturing cost

se tiene que encontrar lo de adentro primero para que se cree la organizacion fija de los componentes y sea el mas chiquito area.

y despues se saca el mas grande.

empiezas de abajo hacia arriba.

area minimization

aspect ratio as close as to target value.

a square chip is more desirable aspect ratio 1

# total wirelength

mas largo el cable mas <b> poder </b> necesitas para que pase la corriente por ahi. 

por eso se achica.

power minimization may also seek to shorten all routes.

manufacturing cost makes all wires shorter.

there may not be routing resources to complete all connections.

tienes que minizar el largo de la ruta.

<!-- son arboles -->

connection matrix C

minimum spanning tree

the total 

distance * number of cables = total distance


minimum spanning tree cost of net net 

Lmnst(net)

steiner minimum tress in a weighted graph.

Combination of Area and Total wirelength

wirelength is optimized based on a constraint

un constraint es diferente a una optimizacion

si quieres lograr un chip mas rapido aqui esta el secreto.

static timing analysis to identify interconnects that lie on critical paths.

if timing is violated the floorplan is modified para que no se viole el tiempo.

regla numero 1 de los chips, no se puede violar el tiempo. 

# Terminology

<b> rectangular dissection: </b> nonoverlapping rectangles

<b> slicing floorplan: </b> is a rectangular dissection obtained by repeatedly dividing each rectangle recursively, starting with the entire chip area, into two smaller rectangles using an horizontal or vertical cutline.

<!-- el chip la logica -->

<b> slicing tree: </b> is an ordered binary treewith k leaves and k-1 internal nodes where each leave
represents a block and each internal node represents an horizontal or vertical cutline. 
every slicing flooplan can be represented by a slicing tree. another characteristic is has two children 
whose left right order determines the location of the blocks relative to the cutline.

<!-- se utilizaba un arbol de  rojos y negros  -->
<!-- un arbol de slicing  -->

# non slicing floor plan 

![ale](nonslicing.png)

# slicing floor plan

![ale](tree.png)

# hierarchical floorplan 

can have wheels

![ale](wheel.png)

# order 

number of childs

# constraint graph pair

is a floorplan representation that consists o two directed graphs

- vertical constraint graph 

- horizontal constraint graph

floorplan

son productos del floorplan

- horizontal constraint graph dirigido

- vertical constraint graph 

node weights represent the heights of the corresponding blocks.

es que conexiones hay de forma vertical

es que conexiones hay de forma horizontal

the longest path in vcg is the minimum heihgt 

the longest pathis the minimum width.


# sequence pair 

block permutations.

s+ a b  S_ a b left

S+ a b  S_ b a above



    floor plan   ->   constraint graph pair   ->     sequence pair

                    t

                    ^
                    |
         
         create nodes a b c d e 

                    ^
                    |

                    s    



        s   ->  create nodes a b c d e    ->  t 


add a directed edge if mi is below mj

si importan las posiciones

# floorplan to sequence pair

te esta diciendo posiciones de los bloques relativos a otros bloques 

solo se generan dos listas s+ y s_

by reading the relative spatial constraints from vcg and hcg


# sequence pair to floorplan

the origin denotes the starting location at which the first block should be placed.

packing direction is left and down.

finding the x coordinates of each block = lcs(S+ , S_)
finding the y coordinates of each block = lcs(S+R, S_)



floorplan sizing determines the minimum area of the floorplan 

as well as the associated orientations and dimensions o each individual block

cluster growth and simulated annealing minimize the total length of interconnect

simultaneoulsy optimize wirelength and area

# floorplan sizing 


shape functions and corner points

the height of the block es una funcion de su width





    h_block(w) = area(block)
                    /
                    w



el height y el wifth pueden ser lo que sea 

![ale](function.png)


LB(hblock)

si puedes pero no tiene sentido porque lo que quieres es que se mas pequeno

bloquea que el height se haga mas pequeno y que el width se haga mas grande

y ese es lo mismo

esta analizando las alturas y ondos 

el espacio de los dos al mismo tiempo

si es discreto


    h_block(w) = area(block)
                -------------
                    w


any block height h >= al limite minimo hblock(W) is legal.


![ale](function_with_limits.png)

haz de cuenta que tu puedes tomar cualquier punto de ahi pero no seria el minimo.

es una funcion de minimizacion.

corner poiints discreto el pedo y solo tienes dos movimientos

la realidad es asi pero.

construct the shape functions of all individual blocks.

determine the shape function of the top-level floorplan from the shape functions of the individual blocks using a bottom up strategy.

perform hoizontal and vertical composition until the optimal size and shape of the top level floorplan are determined.

from the corner point that corresponds to the minimum top level floorplan area trace back to each blocks shape function to find that blocks dimension and location.


3.8

este se minimiza menos por que esta mas gordo 

y este se minimiza mas porque esta mas pequeno 

step 1: 

construct the shape functions of each block

therefore different floorplan trees must be invertigated to find a good solution.

ha(W) 

hb(W)

tu quieres minimizar hf(W)

    hf(W) = ha(W) + hb(W)

    4 + 5=9

    2 + 5=7




<!-- esta tomando la composicion de las dos  -->


<!-- por eso tienes que minimizar las dos -->



superimposed for vertical composition

pero pueden ir rotados lo que s

the potential floor plans of F are the corner points of hf(W)

horizontal composition y es lo mismo

hf(W)

ahora sumas en lateral 

antes sumabas en vertical. esos son lo corner points 

y la minimizas.


creo que es la misma funcion nomas te pivoteas diferente 

y pones los puntitos de este lado 

pones los puntitos de este lado

calcularla y minimizarla


W b      W a

2 x 4 y 3 x 5

5 x 5 = 25

me faltan las posiciones relativas

stockmeyers algorithm for slicing floorplans.

minimize the total bounding box area.

in floorplan sizing 

if a block or subplan already fits a 3x3 you dont want a bigger box you 

remove those bigger boxes from existing inside block class

# cluster growth

you put all blocks 

best accomodate the objective function of the of the floorplan.

linear ordering algorithms are offten invoked to produce initial placement solutions for iterative improvement simmulated annealing.

linear ordering is to minimize the total wirelength of connections between blocks.

new nets: N3 N4 have no pins on any block from the partially constructed ordering

terminated nets: have no other incident blocks that are unplaced N1 N2

continuing nets: have at least one pin on the ordered set and one pin on an unordered block. N5

The ordering of a particular block m.

necesitas poner el temporal en el diccionario para ver que tan grande ya sabes que es valido

ahora tienes que ver que tan grande queda y escoges el mas pequeno


<!-- pin placement -->

Given the large geometric sizes of blocks the terminal locations of nets connecting these blocks are very important.

performance and power consumption.

io pins and their locations are usually on the periphery of the block.

to reduce interconnect length.

estos cables estan mas arriba y van verticalmente y se conectan con vias a metal 1 que van horizontalmente y esas se conectan con contacts hacia el polisilicon

net crossings are minimized with concentric circles


# concentric circles

inner pins will be assigned later

outer pins will be assigned first

the algorithm uses two concentric circles an inner circle for the block under consideration and an outer circle for the pins in the other blocks 

the goal is to assign legal pin locations to both circles such that there is no net overlap.


it is used after floorplanning 

solves a 1 to 1 pin matching problem around each block independently.
euclidean wirelength

current supplied to the chip steadily increase with each technology generation.

power and ground nets.

power ground planning

power ground distribution network 

supply io pads.

bumps

Voltage drop

tens of milliamperes 

glock gating

fluctuations

estimate chip power

use o low v devices 

use of clock gating for low power 

quantity and placement of capacitors that mitigate switching noise.

power and ground rings per block or abutted blocks.

camino hamiltonio

se tienen que hacer dos caminos uno de ggrouind y otro de vdd 

los caminos hamiltonios

y luego se agrandan pa que corra mas fuerte


placement determine the locations of standard cells within each block.

las celulas son mas chiquitas que los bloques.

minimizing the total length of connections between elements.

global placement

assign general locations to movable objects.

legal cell sites and enforces nonoverlapping constraints.

circuit delay for the purpose of timing optimization.


to improve the routability of P X(P) and Y(P) must be minimized.

horizontal cutlines 

vertical cutlines 




