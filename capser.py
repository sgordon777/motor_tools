import serial
import argparse
import sys


# python capser.py /dev/ttyUSB0 921600 ./serdat.bin -e
# python bin_2_csv.py 'Lfffffff' ./serdata.bin  12
def main():
    parser = argparse.ArgumentParser(description="Capture serial data to a binary file.")
    parser.add_argument("port", help="Serial port (e.g., COM3 or /dev/ttyUSB0)")
    parser.add_argument("baudrate", type=int, help="Baud rate (e.g., 115200)")
    parser.add_argument("outfile", help="Output binary file to save the data")
    parser.add_argument('-e', '--echo', action='store_true', help='dump to screen')


    args = parser.parse_args()

    try:
        with serial.Serial(
            port=args.port,
            baudrate=args.baudrate,
            bytesize=serial.EIGHTBITS,
            stopbits=serial.STOPBITS_ONE,
            parity=serial.PARITY_NONE,
            timeout=None,  # blocking read
        ) as ser, open(args.outfile, "wb") as f:
            print(f"Capturing from {args.port} at {args.baudrate} baud, echo to screen? {args.echo}. Saving to {args.outfile}... (Ctrl+C to stop)")
            while True:
                data = ser.read(1)  # read in chunks
                if data:
                    f.write(data)
                    if args.echo:
                        b_str = '' 
                        try:
                            b_str = data.decode('utf-8', errors='replace')
                            print(b_str, end='')
                        except Exception:
                            print(f"\\x{data[0]:02x}", end='')
                              
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
