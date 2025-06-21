import lz4.frame
def Compress(filepath):

    with open(filepath, 'rb') as f_in:
        data = f_in.read()
        compressed = lz4.frame.compress(data)

    with open(filepath, 'wb') as f_out:
        f_out.write(compressed)

    return 1