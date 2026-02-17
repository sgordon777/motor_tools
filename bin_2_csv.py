#!/usr/bin/env python3
import sys
import struct
import csv

# python bin_2_csv.py 'Lfffffff' ./serdata.bin  12

def main():
    if len(sys.argv) < 3:
        print(f"Usage: {sys.argv[0]} \"<iiif\" input.bin", file=sys.stderr)
        sys.exit(1)

    fmt = sys.argv[1]          # struct format string
    bin_path = sys.argv[2]
    if len(sys.argv) == 4:
    	offs = int(sys.argv[3])
    else:
    	offs = 0

    try:
        record_size = struct.calcsize(fmt)
    except struct.error as e:
        print(f"Invalid struct format: {e}", file=sys.stderr)
        sys.exit(1)

    try:
        f = open(bin_path, "rb")
    except OSError as e:
        print(f"Could not open '{bin_path}': {e}", file=sys.stderr)
        sys.exit(1)

    junk = f.read(offs)
    writer = csv.writer(sys.stdout, lineterminator='\n')

    with f:
        while True:
            chunk = f.read(record_size)
            if not chunk:
                break

            if len(chunk) != record_size:
                print(f"Warning: ignoring trailing {len(chunk)} bytes (partial record)",
                      file=sys.stderr)
                break

            try:
                values = struct.unpack(fmt, chunk)
            except struct.error as e:
                print(f"Unpack error: {e}", file=sys.stderr)
                sys.exit(1)

            writer.writerow(values)

if __name__ == "__main__":
    main()


#	Code	C Type			Python Type		Size
#	b		signed char		int				1 byte
#	B		unsigned char	int				1 byte
#	h		signed short	int				2 bytes
#	H		unsigned short	int				2 bytes
#	i		signed int		int				4 bytes
#	I		unsigned int	int				4 bytes
#	l		signed long		int				8 bytes
#	L		unsigned long	int				8 bytes
#	q		signed long 	long			int	8 bytes
#	Q		unsigned long 	long			int	8 bytes
#	?		bool			bool			1 byte    
#	f		float							4 bytes (IEEE-754)
#	d		double							8 bytes (IEEE-754)
#	x		pad byte (unused)
#	c		char (bytes of length 1)
#	s		char[] (string); length determined by number prefix, e.g. 10s
#	p		Pascal string
#	P		void* (pointer-sized int, platform dependent)
#   Specifier
#	<		Little-endian, standard sizes
#	>		Big-endian, standard sizes
#	!		Network (big-endian)
#	=		Native endianness, standard sizes
#	@		Native endianness, native alignment